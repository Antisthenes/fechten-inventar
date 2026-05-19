import pytest

from items.admin import CustomUserAdmin
from items.models import User

USER_CHANGELIST_URL = "/admin/items/user/"
SIGNUP_URL = "/signup/"
LOGIN_URL = "/login/"
PASSWORD = "complex-pw-1234"


@pytest.fixture
def superuser(db):
    return User.objects.create_superuser(
        username="root@example.com",
        email="root@example.com",
        password=PASSWORD,
    )


@pytest.fixture
def pending_user(db):
    return User.objects.create_user(
        username="pending@example.com",
        email="pending@example.com",
        password=PASSWORD,
        is_active=False,
    )


@pytest.fixture
def approved_user(db):
    return User.objects.create_user(
        username="approved@example.com",
        email="approved@example.com",
        password=PASSWORD,
        is_active=True,
    )


@pytest.mark.django_db
def test_list_display_surfaces_approval_relevant_fields():
    assert "email" in CustomUserAdmin.list_display
    assert "first_name" in CustomUserAdmin.list_display
    assert "last_name" in CustomUserAdmin.list_display
    assert "date_joined" in CustomUserAdmin.list_display
    assert "is_active" in CustomUserAdmin.list_display


@pytest.mark.django_db
def test_changelist_shows_pending_user(client, superuser, pending_user):
    client.force_login(superuser)
    response = client.get(USER_CHANGELIST_URL)
    assert response.status_code == 200
    assert b"pending@example.com" in response.content


@pytest.mark.django_db
def test_is_active_filter_isolates_pending_users(
    client, superuser, pending_user, approved_user
):
    client.force_login(superuser)
    response = client.get(USER_CHANGELIST_URL + "?is_active__exact=0")
    assert response.status_code == 200
    assert b"pending@example.com" in response.content
    assert b"approved@example.com" not in response.content


@pytest.mark.django_db
def test_signup_then_admin_approves_then_login_succeeds(client, superuser):
    """End-to-end AE3: visitor signs up, admin flips is_active, member logs in."""
    signup_response = client.post(
        SIGNUP_URL,
        {
            "email": "anna@example.com",
            "first_name": "Anna",
            "last_name": "Schmidt",
            "password1": PASSWORD,
            "password2": PASSWORD,
        },
    )
    assert signup_response.status_code == 302
    pending = User.objects.get(email="anna@example.com")
    assert pending.is_active is False

    client.force_login(superuser)
    change_url = f"/admin/items/user/{pending.pk}/change/"
    get_change = client.get(change_url)
    assert get_change.status_code == 200

    approve_response = client.post(
        change_url,
        {
            "username": pending.username,
            "email": pending.email,
            "first_name": pending.first_name,
            "last_name": pending.last_name,
            "is_active": "on",
            "date_joined_0": pending.date_joined.strftime("%Y-%m-%d"),
            "date_joined_1": pending.date_joined.strftime("%H:%M:%S"),
            "last_login_0": "",
            "last_login_1": "",
            "initial-date_joined_0": pending.date_joined.strftime("%Y-%m-%d"),
            "initial-date_joined_1": pending.date_joined.strftime("%H:%M:%S"),
            "_save": "Save",
        },
    )
    assert approve_response.status_code == 302
    pending.refresh_from_db()
    assert pending.is_active is True

    client.logout()
    login_response = client.post(
        LOGIN_URL, {"username": "anna@example.com", "password": PASSWORD}
    )
    assert login_response.status_code == 302
    assert login_response.url == "/"
