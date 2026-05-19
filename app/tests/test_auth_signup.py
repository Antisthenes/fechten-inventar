import pytest

from items.models import User

SIGNUP_URL = "/signup/"
SIGNUP_PENDING_URL = "/signup/pending/"
LOGIN_URL = "/login/"
PASSWORD = "complex-pw-1234"


def _valid_payload(**overrides):
    data = {
        "email": "anna@example.com",
        "first_name": "Anna",
        "last_name": "Schmidt",
        "password1": PASSWORD,
        "password2": PASSWORD,
    }
    data.update(overrides)
    return data


@pytest.fixture
def existing_user(db):
    return User.objects.create_user(
        username="anna@example.com",
        email="anna@example.com",
        password=PASSWORD,
        is_active=True,
    )


@pytest.fixture
def authenticated_client(client, db):
    user = User.objects.create_user(
        username="member@example.com",
        email="member@example.com",
        password=PASSWORD,
    )
    client.force_login(user)
    return client


@pytest.mark.django_db
def test_get_renders_signup_page(client):
    response = client.get(SIGNUP_URL)
    assert response.status_code == 200
    body = response.content.decode("utf-8")
    assert "Registrieren" in body


@pytest.mark.django_db
def test_get_pending_renders_with_login_link(client):
    response = client.get(SIGNUP_PENDING_URL)
    assert response.status_code == 200
    body = response.content.decode("utf-8")
    assert "Konto wird geprüft" in body
    assert f'href="{LOGIN_URL}"' in body


@pytest.mark.django_db
def test_valid_signup_creates_inactive_user_and_redirects(client):
    response = client.post(SIGNUP_URL, _valid_payload())
    assert response.status_code == 302
    assert response.url == SIGNUP_PENDING_URL

    user = User.objects.get(email="anna@example.com")
    assert user.is_active is False
    assert user.username == "anna@example.com"
    assert user.first_name == "Anna"
    assert user.last_name == "Schmidt"
    assert user.password != PASSWORD
    assert user.check_password(PASSWORD)


@pytest.mark.django_db
def test_authenticated_user_get_redirects_away_from_signup(authenticated_client):
    response = authenticated_client.get(SIGNUP_URL)
    assert response.status_code == 302
    assert response.url == "/"


@pytest.mark.django_db
def test_authenticated_user_post_does_not_create_signup(authenticated_client):
    before = User.objects.count()
    response = authenticated_client.post(SIGNUP_URL, _valid_payload())
    assert response.status_code == 302
    assert response.url == "/"
    assert User.objects.count() == before


@pytest.mark.django_db
def test_authenticated_user_get_pending_redirects(authenticated_client):
    response = authenticated_client.get(SIGNUP_PENDING_URL)
    assert response.status_code == 302
    assert response.url == "/"


@pytest.mark.django_db
def test_duplicate_email_renders_form_error(client, existing_user):
    response = client.post(SIGNUP_URL, _valid_payload(email="anna@example.com"))
    assert response.status_code == 200
    assert User.objects.filter(email="anna@example.com").count() == 1
    body = response.content.decode("utf-8")
    assert "anna@example.com" in body
    assert "already exists" in body.lower() or "existiert bereits" in body.lower()


@pytest.mark.django_db
def test_case_different_duplicate_email_renders_form_error(client, existing_user):
    response = client.post(SIGNUP_URL, _valid_payload(email="Anna@Example.com"))
    assert response.status_code == 200
    assert User.objects.filter(email__iexact="anna@example.com").count() == 1


@pytest.mark.django_db
def test_whitespace_padded_duplicate_email_renders_form_error(client, existing_user):
    response = client.post(SIGNUP_URL, _valid_payload(email="  anna@example.com  "))
    assert response.status_code == 200
    assert User.objects.filter(email="anna@example.com").count() == 1


@pytest.mark.django_db
def test_password_mismatch_renders_form_error(client):
    response = client.post(
        SIGNUP_URL, _valid_payload(password1=PASSWORD, password2="different-pw-9999")
    )
    assert response.status_code == 200
    assert User.objects.count() == 0


@pytest.mark.django_db
def test_too_short_password_renders_form_error(client):
    response = client.post(
        SIGNUP_URL, _valid_payload(password1="short", password2="short")
    )
    assert response.status_code == 200
    assert User.objects.count() == 0
    body = response.content.decode("utf-8")
    assert "8" in body or "short" in body.lower()


@pytest.mark.django_db
def test_missing_first_name_renders_form_error(client):
    response = client.post(SIGNUP_URL, _valid_payload(first_name=""))
    assert response.status_code == 200
    assert User.objects.count() == 0


@pytest.mark.django_db
def test_signup_then_login_fails_until_activated(client):
    client.post(SIGNUP_URL, _valid_payload())
    user = User.objects.get(email="anna@example.com")
    assert user.is_active is False

    response = client.post(
        LOGIN_URL, {"username": "anna@example.com", "password": PASSWORD}
    )
    assert response.status_code == 200
    assert "Please enter a correct E-Mail" in response.content.decode("utf-8")

    user.is_active = True
    user.save(update_fields=["is_active"])

    response = client.post(
        LOGIN_URL, {"username": "anna@example.com", "password": PASSWORD}
    )
    assert response.status_code == 302
    assert response.url == "/"
