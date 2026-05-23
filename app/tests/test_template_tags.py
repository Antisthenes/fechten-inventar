from django.template import Context, Template
from django.urls import reverse
import pytest

from items.models import Alias, Category, Item, User


def _render(condition):
    template = Template("{% load item_display %}{% condition_badge condition %}")
    return template.render(Context({"condition": condition}))


def test_condition_badge_renders_neu_label():
    assert "Neu" in _render("new")


def test_condition_badge_renders_gut_label():
    assert "Gut" in _render("good")


def test_condition_badge_renders_akzeptabel_label():
    assert "Akzeptabel" in _render("fair")


def test_condition_badge_renders_schlecht_label():
    assert "Schlecht" in _render("poor")


def test_condition_badge_unknown_value_falls_back_to_raw():
    rendered = _render("retired")
    assert "retired" in rendered


def test_condition_badge_none_does_not_crash():
    rendered = _render(None)
    assert "<span" in rendered


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="member", email="member@example.com", password="pw"
    )


@pytest.fixture
def category(db):
    return Category.objects.create(name="Jacken")


@pytest.mark.django_db
@pytest.mark.parametrize(
    "condition,label",
    [
        (Item.Condition.NEW, "Neu"),
        (Item.Condition.GOOD, "Gut"),
        (Item.Condition.FAIR, "Akzeptabel"),
        (Item.Condition.POOR, "Schlecht"),
    ],
)
def test_item_detail_renders_condition_label(client, user, category, condition, label):
    item = Item.objects.create(category=category, condition=condition)
    Alias.objects.create(item=item, code=f"X-{condition}", is_canonical=True)
    client.force_login(user)
    response = client.get(reverse("item_detail", args=[item.pk]))
    assert response.status_code == 200
    assert label.encode() in response.content
