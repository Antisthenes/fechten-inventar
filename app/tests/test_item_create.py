from django.urls import reverse
import pytest

from items.models import Alias, Category, Item, User

CREATE_URL = "/items/new/"


@pytest.fixture
def category(db):
    return Category.objects.create(name="Jacken")


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="member", email="member@example.com", password="pw"
    )


def _formset_payload(category, codes):
    data = {
        "category": str(category.pk),
        "size": "",
        "condition": Item.Condition.GOOD,
        "notes": "",
        "aliases-TOTAL_FORMS": str(len(codes)),
        "aliases-INITIAL_FORMS": "0",
        "aliases-MIN_NUM_FORMS": "1",
        "aliases-MAX_NUM_FORMS": "1000",
    }
    for i, code in enumerate(codes):
        data[f"aliases-{i}-code"] = code
    return data


@pytest.mark.django_db
def test_anonymous_get_redirects_to_login(client):
    response = client.get(CREATE_URL)
    assert response.status_code == 302
    assert response.url == f"/login/?next={CREATE_URL}"


@pytest.mark.django_db
def test_authenticated_get_renders_form(client, user, category):
    client.force_login(user)
    response = client.get(CREATE_URL)
    assert response.status_code == 200
    assert b'name="category"' in response.content
    assert b'name="aliases-0-code"' in response.content
    assert b"Hauptbezeichnung" in response.content


@pytest.mark.django_db
def test_authenticated_get_uses_material_wording(client, user, category):
    client.force_login(user)
    response = client.get(CREATE_URL)
    body = response.content.decode()
    assert "Material hinzufügen" in body  # heading + tab label
    assert "Hinzufügen" in body  # submit button label
    assert "Neues Item anlegen" not in body
    # The bare verb "Anlegen" must not survive as a CTA; only allowed in
    # German compounds (none currently in this template).
    assert "Anlegen<" not in body


@pytest.mark.django_db
def test_sticky_submit_button_targets_form_via_form_attribute(client, user, category):
    """U8: the primary submit button lives in the sticky-action zone outside
    the <form> tag, wired back via the HTML5 form="<id>" attribute."""
    client.force_login(user)
    response = client.get(CREATE_URL)
    body = response.content.decode()
    # The form must have a stable id the sticky button can target.
    assert 'id="item-create-form"' in body
    # The hero "Hinzufügen" submit button must declare form="item-create-form".
    # Locate the sticky-action region so we don't pick up a different button.
    sticky_start = body.index('class="fi-sticky-action"')
    sticky_region = body[sticky_start : sticky_start + 600]
    assert 'form="item-create-form"' in sticky_region
    assert "Hinzufügen" in sticky_region


@pytest.mark.django_db
def test_form_uses_german_field_labels(client, user, category):
    client.force_login(user)
    response = client.get(CREATE_URL)
    body = response.content.decode()
    for label in ("Kategorie", "Größe", "Zustand", "Notizen"):
        assert label in body, f"missing German label: {label}"
    for english in ("Category", "Size", "Notes"):
        assert english not in body, f"residual English label: {english}"


@pytest.mark.django_db
def test_post_single_alias_creates_item_and_redirects(client, user, category):
    client.force_login(user)
    response = client.post(CREATE_URL, _formset_payload(category, ["ABC-1"]))

    assert Item.objects.count() == 1
    item = Item.objects.get()
    assert response.status_code == 302
    assert response.url == reverse("item_detail", args=[item.pk])

    aliases = list(item.aliases.all())
    assert len(aliases) == 1
    assert aliases[0].code == "ABC-1"
    assert aliases[0].is_canonical is True


@pytest.mark.django_db
def test_post_multiple_aliases_marks_first_canonical(client, user, category):
    client.force_login(user)
    response = client.post(CREATE_URL, _formset_payload(category, ["ABC-1", "ABC-2"]))

    assert response.status_code == 302
    item = Item.objects.get()
    canonical = item.aliases.filter(is_canonical=True)
    assert canonical.count() == 1
    assert canonical.get().code == "ABC-1"
    assert item.aliases.filter(is_canonical=False, code="ABC-2").exists()


@pytest.mark.django_db
def test_post_lowercase_code_is_uppercased(client, user, category):
    client.force_login(user)
    client.post(CREATE_URL, _formset_payload(category, ["abc-1"]))
    assert Alias.objects.get().code == "ABC-1"


@pytest.mark.django_db
def test_post_whitespace_code_is_stripped(client, user, category):
    client.force_login(user)
    client.post(CREATE_URL, _formset_payload(category, ["  ABC-1  "]))
    assert Alias.objects.get().code == "ABC-1"


@pytest.mark.django_db
def test_post_within_form_duplicates_after_normalization_rejected(
    client, user, category
):
    client.force_login(user)
    response = client.post(
        CREATE_URL, _formset_payload(category, ["abc-1", "  ABC-1  "])
    )
    assert response.status_code == 200
    assert Item.objects.count() == 0
    assert b"mehrfach" in response.content


@pytest.mark.django_db
def test_post_zero_aliases_rejected(client, user, category):
    client.force_login(user)
    response = client.post(CREATE_URL, _formset_payload(category, [""]))
    assert response.status_code == 200
    assert Item.objects.count() == 0


@pytest.mark.django_db
def test_post_within_form_identical_codes_rejected(client, user, category):
    client.force_login(user)
    response = client.post(
        CREATE_URL, _formset_payload(category, ["ABC-1", "ABC-1"])
    )
    assert response.status_code == 200
    assert Item.objects.count() == 0
    assert b"mehrfach" in response.content


@pytest.mark.django_db
def test_post_collision_with_existing_alias_rejected(client, user, category):
    client.force_login(user)
    existing = Item.objects.create(category=category)
    Alias.objects.create(item=existing, code="96/3", is_canonical=True)

    response = client.post(CREATE_URL, _formset_payload(category, ["96/3"]))
    assert response.status_code == 200
    assert Item.objects.count() == 1  # only the pre-existing item
    assert b"96/3" in response.content
    assert str(existing).encode() in response.content


@pytest.mark.django_db
def test_post_with_one_valid_and_one_empty_row_creates_item_with_one_alias(
    client, user, category
):
    client.force_login(user)
    response = client.post(CREATE_URL, _formset_payload(category, ["ABC-1", ""]))

    assert response.status_code == 302
    item = Item.objects.get()
    assert item.aliases.count() == 1
    assert item.aliases.get().code == "ABC-1"


@pytest.mark.django_db
def test_post_add_alias_button_renders_extra_row_without_creating(
    client, user, category
):
    client.force_login(user)
    payload = _formset_payload(category, ["ABC-1"])
    payload["_add_alias"] = "1"
    response = client.post(CREATE_URL, payload)

    assert response.status_code == 200
    assert Item.objects.count() == 0
    # Re-rendered with two rows now (one filled, one empty).
    assert b'name="aliases-1-code"' in response.content
    assert b'name="aliases-TOTAL_FORMS" value="2"' in response.content


@pytest.mark.django_db
def test_post_missing_category_rejected(client, user, category):
    client.force_login(user)
    payload = _formset_payload(category, ["ABC-1"])
    payload["category"] = ""
    response = client.post(CREATE_URL, payload)
    assert response.status_code == 200
    assert Item.objects.count() == 0
