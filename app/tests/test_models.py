import pytest

from items.models import Category, Item, Loan, User


@pytest.fixture
def user(db):
    return User.objects.create_user(username="tester", password="pass")


@pytest.fixture
def item(db):
    category = Category.objects.create(name="Jacken")
    return Item.objects.create(name="Fechtjacke", category=category, quantity=3)


@pytest.mark.django_db
def test_available_quantity_decreases_with_active_loans(item, user):
    assert item.available_quantity == 3

    Loan.objects.create(item=item, borrower=user)
    assert item.available_quantity == 2

    Loan.objects.create(item=item, borrower=user)
    assert item.available_quantity == 1
