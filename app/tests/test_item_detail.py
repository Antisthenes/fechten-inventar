from django.test import override_settings
from django.urls import reverse
import pytest

from items.models import Alias, Category, Item, User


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
    item = Item.objects.create(
        category=category,
        size="M",
        condition=Item.Condition.POOR,
        notes="Reißverschluss klemmt",
    )
    Alias.objects.create(item=item, code="3/HR", is_canonical=True)
    Alias.objects.create(item=item, code="ALT-3", is_canonical=False)
    return item


@pytest.mark.django_db
def test_anonymous_get_redirects_to_login(client, item):
    url = reverse("item_detail", args=[item.pk])
    response = client.get(url)
    assert response.status_code == 302
    assert response.url == f"/login/?next={url}"


@pytest.mark.django_db
def test_authenticated_get_renders_canonical_code(client, user, item):
    client.force_login(user)
    response = client.get(reverse("item_detail", args=[item.pk]))
    assert response.status_code == 200
    assert b"3/HR" in response.content


@pytest.mark.django_db
def test_response_lists_every_alias(client, user, item):
    client.force_login(user)
    response = client.get(reverse("item_detail", args=[item.pk]))
    assert b"3/HR" in response.content
    assert b"ALT-3" in response.content


@pytest.mark.django_db
def test_response_shows_category_size_condition(client, user, item):
    client.force_login(user)
    response = client.get(reverse("item_detail", args=[item.pk]))
    assert b"Jacken" in response.content
    assert b"M" in response.content
    assert b"Schlecht" in response.content


@pytest.mark.django_db
def test_missing_item_returns_404(client, user):
    client.force_login(user)
    response = client.get(reverse("item_detail", args=[9999]))
    assert response.status_code == 404


@pytest.mark.django_db
@override_settings(DEBUG=False, ALLOWED_HOSTS=["*"])
def test_404_template_renders_german_message(client, user):
    client.force_login(user)
    response = client.get(reverse("item_detail", args=[9999]))
    assert response.status_code == 404
    assert b"Gegenstand nicht gefunden" in response.content


@pytest.mark.django_db
def test_condition_and_notes_shown_together(client, user, item):
    """Covers AE4: repair detail visible alongside condition label."""
    client.force_login(user)
    response = client.get(reverse("item_detail", args=[item.pk]))
    body = response.content.decode()
    assert "Schlecht" in body
    assert "Reißverschluss klemmt" in body


@pytest.mark.django_db
def test_item_with_only_canonical_alias_renders(client, user, category):
    item = Item.objects.create(category=category)
    Alias.objects.create(item=item, code="ONLY-1", is_canonical=True)
    client.force_login(user)
    response = client.get(reverse("item_detail", args=[item.pk]))
    assert response.status_code == 200
    assert response.content.count(b"ONLY-1") >= 1


@pytest.mark.django_db
def test_item_without_canonical_alias_falls_back_to_gegenstand_heading(
    client, user, category
):
    # Defensive — Item Identity v1 invariants ensure every item has a
    # canonical alias, but the template still carries a fallback that
    # must read in German ("Gegenstand"), not the English "Item".
    item = Item.objects.create(category=category)
    client.force_login(user)
    response = client.get(reverse("item_detail", args=[item.pk]))
    assert response.status_code == 200
    assert f"Gegenstand #{item.pk}".encode() in response.content
    assert f"Item #{item.pk}".encode() not in response.content
