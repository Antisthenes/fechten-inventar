"""Shell tests for the mobile-first base.html layout (U4).

The shell is the persistent app frame around every page: top app bar with brand +
avatar-as-logout, and a persistent bottom tab bar with the primary nav. These tests
assert behaviour and content, never on Tailwind classes or visual styling.
"""
import re

from django.urls import reverse
import pytest

from items.models import User


def _tab_with_aria_current(body, label):
    """True if a tab <a> with the given label carries aria-current="page"."""
    pattern = (
        r'<a [^>]*aria-current="page"[^>]*>\s*'
        + re.escape(label)
        + r'\s*</a>'
    )
    return re.search(pattern, body) is not None


def _avatar_button_text(body):
    """Return the visible text inside the avatar logout button, stripped."""
    m = re.search(
        r'<button[^>]*aria-label="Abmelden"[^>]*>(.*?)</button>',
        body,
        re.DOTALL,
    )
    return m.group(1).strip() if m else None


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="member",
        email="member@example.com",
        password="pw",
        first_name="Erika",
        last_name="Mustermann",
    )


@pytest.mark.django_db
def test_authenticated_page_renders_top_bar_and_bottom_tabbar(client, user):
    client.force_login(user)
    response = client.get(reverse("item_lookup"))
    body = response.content.decode()

    # Brand link
    assert "Fechten-Inventar" in body

    # Bottom tab bar present with both tabs
    assert 'aria-label="Hauptnavigation"' in body
    assert "Suchen" in body
    assert "Hinzufügen" in body

    # Avatar-as-logout: a logout form containing a submit button.
    # The logout URL is /logout/ (project urls don't mount django.contrib.auth.urls).
    assert 'action="/logout/"' in body
    assert 'aria-label="Abmelden"' in body
    # Initials derived from first_name + last_name.
    assert "EM" in body


@pytest.mark.django_db
def test_avatar_falls_back_to_email_initial_when_name_missing(client, db):
    nameless = User.objects.create_user(
        username="noname", email="zappa@example.com", password="pw"
    )
    client.force_login(nameless)
    response = client.get(reverse("item_lookup"))
    body = response.content.decode()
    assert _avatar_button_text(body) == "Z"


@pytest.mark.django_db
def test_anonymous_login_page_does_not_render_tabbar(client):
    response = client.get(reverse("login"))
    body = response.content.decode()
    assert response.status_code == 200
    # Brand link is still shown (pre-login chrome).
    assert "Fechten-Inventar" in body
    # No tab bar, no avatar form.
    assert 'aria-label="Hauptnavigation"' not in body
    assert 'aria-label="Abmelden"' not in body


@pytest.mark.django_db
def test_active_tab_uses_aria_current_on_item_lookup(client, user):
    client.force_login(user)
    response = client.get(reverse("item_lookup"))
    body = response.content.decode()
    assert _tab_with_aria_current(body, "Suchen")
    assert not _tab_with_aria_current(body, "Hinzufügen")


@pytest.mark.django_db
def test_active_tab_uses_aria_current_on_item_create(client, user):
    client.force_login(user)
    response = client.get(reverse("item_create"))
    body = response.content.decode()
    assert _tab_with_aria_current(body, "Hinzufügen")
    assert not _tab_with_aria_current(body, "Suchen")


# --- Sticky-action slot (U5) ----------------------------------------------
#
# Child templates fill {% block sticky_action %} with one .fi-sticky-action
# element containing a hero CTA. When the block is not overridden, no
# .fi-sticky-action element renders. Tested by rendering inline templates
# through the configured engine so we don't need a dedicated test view.

from django.template import engines  # noqa: E402
from django.test import RequestFactory  # noqa: E402


def _render(template_string, user):
    request = RequestFactory().get("/")
    request.user = user
    template = engines["django"].from_string(template_string)
    return template.render({"request": request, "user": user}, request=request)


@pytest.mark.django_db
def test_sticky_action_slot_filled_renders_element(user):
    rendered = _render(
        """{% extends "base.html" %}
        {% block sticky_action %}
          <div class="fi-sticky-action">
            <div class="fi-sticky-action-inner">
              <button type="submit">Hero CTA</button>
            </div>
          </div>
        {% endblock %}""",
        user,
    )
    assert 'class="fi-sticky-action"' in rendered
    assert "Hero CTA" in rendered


@pytest.mark.django_db
def test_sticky_action_slot_empty_renders_no_element(user):
    # A child template that does not override the block.
    rendered = _render(
        """{% extends "base.html" %}
        {% block content %}<p>Just content</p>{% endblock %}""",
        user,
    )
    assert "fi-sticky-action" not in rendered


@pytest.mark.django_db
def test_sticky_action_zone_sits_between_main_and_tabbar(user):
    # Structural ordering: <main> then sticky-action element then <nav class="fi-tabbar">.
    # This guarantees the fixed-position element lives in the document where
    # the :has() reservation rule can see it as a sibling of main.
    rendered = _render(
        """{% extends "base.html" %}
        {% block sticky_action %}
          <div class="fi-sticky-action">x</div>
        {% endblock %}""",
        user,
    )
    main_idx = rendered.index("</main>")
    sticky_idx = rendered.index('class="fi-sticky-action"')
    tabbar_idx = rendered.index('class="fi-tabbar"')
    assert main_idx < sticky_idx < tabbar_idx
