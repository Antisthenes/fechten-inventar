from django.db import IntegrityError
from django.test import Client
from django.urls import reverse
import pytest

from items.models import Alias, Category, Item, Loan, User


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="tester", email="tester@example.com", password="pass"
    )


@pytest.fixture
def category(db):
    return Category.objects.create(name="Jacken")


@pytest.fixture
def item(category):
    item = Item.objects.create(category=category)
    Alias.objects.create(item=item, code="96/3", is_canonical=True)
    return item


@pytest.mark.django_db
def test_canonical_alias_provides_str(item):
    assert str(item) == "96/3"


@pytest.mark.django_db
def test_alias_save_uppercases_code(item):
    alias = Alias.objects.create(item=item, code="3/hr", is_canonical=False)
    assert alias.code == "3/HR"


@pytest.mark.django_db
def test_alias_save_strips_whitespace(item):
    alias = Alias.objects.create(item=item, code="  abc-1  ", is_canonical=False)
    assert alias.code == "ABC-1"


@pytest.mark.django_db
def test_multiple_non_canonical_aliases_allowed(item):
    Alias.objects.create(item=item, code="ALT-1", is_canonical=False)
    Alias.objects.create(item=item, code="ALT-2", is_canonical=False)
    assert item.aliases.count() == 3


@pytest.mark.django_db
def test_str_fallback_without_canonical_alias(category):
    item = Item.objects.create(category=category)
    assert str(item) == f"Item #{item.pk}"


@pytest.mark.django_db
def test_duplicate_code_case_insensitive_raises(item, category):
    other = Item.objects.create(category=category)
    with pytest.raises(IntegrityError):
        Alias.objects.create(item=other, code="96/3", is_canonical=True)


@pytest.mark.django_db
def test_two_canonical_aliases_on_same_item_raises(item):
    with pytest.raises(IntegrityError):
        Alias.objects.create(item=item, code="OTHER-1", is_canonical=True)


@pytest.mark.django_db
def test_admin_inline_collision_renders_form_error_not_500(category):
    existing = Item.objects.create(category=category)
    Alias.objects.create(item=existing, code="96/3", is_canonical=True)

    superuser = User.objects.create_superuser(
        username="admin", email="admin@example.com", password="pw"
    )
    client = Client()
    client.force_login(superuser)

    target = Item.objects.create(category=category)
    Alias.objects.create(item=target, code="OTHER-1", is_canonical=True)

    url = reverse("admin:items_item_change", args=[target.pk])
    data = {
        "category": str(category.pk),
        "size": "",
        "condition": Item.Condition.GOOD,
        "notes": "",
        "aliases-TOTAL_FORMS": "2",
        "aliases-INITIAL_FORMS": "1",
        "aliases-MIN_NUM_FORMS": "0",
        "aliases-MAX_NUM_FORMS": "1000",
        "aliases-0-id": str(target.aliases.get(code="OTHER-1").pk),
        "aliases-0-item": str(target.pk),
        "aliases-0-code": "OTHER-1",
        "aliases-0-is_canonical": "on",
        "aliases-1-id": "",
        "aliases-1-item": str(target.pk),
        "aliases-1-code": "96/3",
        "aliases-1-is_canonical": "",
        "_save": "Save",
    }
    response = client.post(url, data)
    assert response.status_code == 200
    assert b"is already an alias" in response.content


@pytest.mark.django_db
def test_mark_returned_closes_loan(item, user):
    loan = Loan.objects.create(item=item, borrower=user)
    assert loan.is_active

    loan.mark_returned()

    assert loan.returned_at is not None
    assert not loan.is_active
