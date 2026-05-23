from django.urls import reverse
import pytest

from items.models import Alias, Category, Item, User

LOOKUP_URL = "/"


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="member", email="member@example.com", password="pw"
    )


@pytest.fixture
def category(db):
    return Category.objects.create(name="Jacken")


@pytest.fixture
def item(category):
    item = Item.objects.create(category=category)
    Alias.objects.create(item=item, code="3/HR", is_canonical=True)
    return item


@pytest.mark.django_db
def test_anonymous_get_redirects_to_login(client):
    response = client.get(LOOKUP_URL)
    assert response.status_code == 302
    assert response.url == f"/login/?next={LOOKUP_URL}"


@pytest.mark.django_db
def test_authenticated_initial_load_shows_form_no_messages(client, user):
    client.force_login(user)
    response = client.get(LOOKUP_URL)
    assert response.status_code == 200
    assert b'name="code"' in response.content
    assert b"Kein Material mit diesem Code gefunden" not in response.content
    assert b"Bitte einen Code eingeben" not in response.content


@pytest.mark.django_db
def test_existing_code_redirects_to_detail(client, user, item):
    client.force_login(user)
    response = client.get(LOOKUP_URL, {"code": "3/HR"})
    assert response.status_code == 302
    assert response.url == reverse("item_detail", args=[item.pk])


@pytest.mark.django_db
def test_lookup_is_case_and_whitespace_insensitive(client, user, item):
    """Covers AE1."""
    client.force_login(user)
    response = client.get(LOOKUP_URL, {"code": "  3/hr  "})
    assert response.status_code == 302
    assert response.url == reverse("item_detail", args=[item.pk])


@pytest.mark.django_db
def test_empty_submission_shows_message(client, user):
    client.force_login(user)
    response = client.get(LOOKUP_URL, {"code": ""})
    assert response.status_code == 200
    assert b"Bitte einen Code eingeben" in response.content


@pytest.mark.django_db
def test_initial_load_vs_empty_submission(client, user):
    client.force_login(user)
    initial = client.get(LOOKUP_URL)
    assert b"Bitte einen Code eingeben" not in initial.content

    submitted = client.get(LOOKUP_URL, {"code": ""})
    assert b"Bitte einen Code eingeben" in submitted.content


@pytest.mark.django_db
def test_lowercase_lookup_finds_uppercase_stored_alias(client, user, category):
    item = Item.objects.create(category=category)
    Alias.objects.create(item=item, code="ABC-1", is_canonical=True)
    client.force_login(user)
    response = client.get(LOOKUP_URL, {"code": "abc-1"})
    assert response.status_code == 302
    assert response.url == reverse("item_detail", args=[item.pk])


@pytest.mark.django_db
def test_unknown_code_shows_not_found_and_creates_nothing(client, user, category):
    """Covers AE3."""
    Item.objects.create(category=category)
    items_before = Item.objects.count()
    aliases_before = Alias.objects.count()

    client.force_login(user)
    response = client.get(LOOKUP_URL, {"code": "xyz-99"})

    assert response.status_code == 200
    assert b"Kein Material mit diesem Code gefunden" in response.content
    assert Item.objects.count() == items_before
    assert Alias.objects.count() == aliases_before


@pytest.mark.django_db
def test_successful_lookup_does_not_mutate(client, user, item):
    client.force_login(user)
    items_before = Item.objects.count()
    aliases_before = Alias.objects.count()

    client.get(LOOKUP_URL, {"code": "3/HR"})

    assert Item.objects.count() == items_before
    assert Alias.objects.count() == aliases_before
