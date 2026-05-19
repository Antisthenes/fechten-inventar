import pytest

from items.models import User

LOGIN_URL = "/login/"
LOGOUT_URL = "/logout/"
ROOT_URL = "/"
ITEM_CREATE_URL = "/items/new/"


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="member@example.com",
        email="member@example.com",
        password="complex-pw-1234",
    )


@pytest.mark.django_db
def test_anonymous_login_page_has_no_logout_form(client):
    response = client.get(LOGIN_URL)
    body = response.content.decode("utf-8")
    assert "Abmelden" not in body
    assert f'action="{LOGOUT_URL}"' not in body


@pytest.mark.django_db
def test_anonymous_login_page_does_not_link_to_gated_views(client):
    response = client.get(LOGIN_URL)
    body = response.content.decode("utf-8")
    assert f'href="{ITEM_CREATE_URL}"' not in body


@pytest.mark.django_db
def test_authenticated_page_renders_logout_button(client, user):
    client.force_login(user)
    response = client.get(ITEM_CREATE_URL)
    assert response.status_code == 200
    body = response.content.decode("utf-8")
    assert "Abmelden" in body
    assert f'action="{LOGOUT_URL}"' in body


@pytest.mark.django_db
def test_post_logout_redirects_to_login_and_clears_session(client, user):
    client.force_login(user)
    response = client.post(LOGOUT_URL)
    assert response.status_code == 302
    assert response.url == LOGIN_URL

    follow = client.get(ITEM_CREATE_URL)
    assert follow.status_code == 302
    assert follow.url.startswith(LOGIN_URL)


@pytest.mark.django_db
def test_get_logout_is_method_not_allowed(client, user):
    client.force_login(user)
    response = client.get(LOGOUT_URL)
    assert response.status_code == 405
