import pytest

from items.models import User

LOGIN_URL = "/login/"


@pytest.fixture
def approved_user(db):
    return User.objects.create_user(
        username="anna@example.com",
        email="anna@example.com",
        password="complex-pw-1234",
        is_active=True,
    )


@pytest.fixture
def inactive_user(db):
    return User.objects.create_user(
        username="bob@example.com",
        email="bob@example.com",
        password="complex-pw-1234",
        is_active=False,
    )


@pytest.mark.django_db
def test_get_renders_template_with_german_labels(client):
    response = client.get(LOGIN_URL)
    assert response.status_code == 200
    body = response.content.decode("utf-8")
    assert "Anmelden" in body
    assert "E-Mail" in body


@pytest.mark.django_db
def test_signup_link_present_on_login_page(client):
    response = client.get(LOGIN_URL)
    body = response.content.decode("utf-8")
    assert "Noch kein Konto? Registrieren" in body
    assert 'href="/signup/"' in body


@pytest.mark.django_db
def test_active_user_can_log_in_and_is_redirected(client, approved_user):
    response = client.post(
        LOGIN_URL,
        {"username": "anna@example.com", "password": "complex-pw-1234"},
    )
    assert response.status_code == 302
    assert response.url == "/"


GENERIC_INVALID_LOGIN = (
    "Please enter a correct E-Mail and password. "
    "Note that both fields may be case-sensitive."
)


def _post_login(client, username, password):
    response = client.post(LOGIN_URL, {"username": username, "password": password})
    assert response.status_code == 200
    return response.content.decode("utf-8")


@pytest.mark.django_db
def test_wrong_password_renders_generic_error(client, approved_user):
    body = _post_login(client, "anna@example.com", "wrong-password")
    assert GENERIC_INVALID_LOGIN in body


@pytest.mark.django_db
def test_unknown_email_renders_same_generic_error_as_wrong_password(client, approved_user):
    wrong_password_body = _post_login(client, "anna@example.com", "wrong-password")
    unknown_email_body = _post_login(client, "ghost@example.com", "complex-pw-1234")
    assert GENERIC_INVALID_LOGIN in wrong_password_body
    assert GENERIC_INVALID_LOGIN in unknown_email_body


@pytest.mark.django_db
def test_inactive_user_correct_password_gets_same_generic_error(
    client, approved_user, inactive_user
):
    inactive_body = _post_login(client, "bob@example.com", "complex-pw-1234")
    assert GENERIC_INVALID_LOGIN in inactive_body
    assert "inactive" not in inactive_body.lower()
