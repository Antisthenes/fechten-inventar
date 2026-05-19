---
title: "Override AuthenticationForm.error_messages when relabeling the username field"
date: 2026-05-19
category: design-patterns
module: items
problem_type: design_pattern
component: authentication
severity: low
applies_when:
  - "Subclassing django.contrib.auth.forms.AuthenticationForm to rename the username field (for example to E-Mail)"
  - "Localising or rewording Django auth form labels in templates or in __init__"
  - "Tests assert on the rendered invalid-login error string, not just the response status"
tags: [django, authentication, forms, error-messages, framework-gotcha, auth-v1]
---

# Override AuthenticationForm.error_messages when relabeling the username field

## Context

Django's `AuthenticationForm` is the standard login form. A common customization — especially for email-as-username flows — is to relabel the `username` field in the subclass's `__init__`:

```python
self.fields["username"].label = "E-Mail"
```

The login template then renders an "E-Mail" label, manual smoke testing looks fine, and everything *appears* to be wired correctly. The hidden mismatch only surfaces under a test that asserts on the actual rendered error string: on wrong password / unknown account, Django returns `"Please enter a correct username and password. Note that both fields may be case-sensitive."` — still saying "username". The form label says one thing, the error says another, and a status-only test (`response.status_code == 200`) cannot distinguish a successfully-rendered success page from a successfully-rendered error page.

## Guidance

Override `error_messages["invalid_login"]` on the subclass with a hardcoded literal (no `%(username)s` placeholder), and spread the parent's `error_messages` to preserve unrelated keys like `inactive`:

```python
# app/items/forms.py
from django.contrib.auth.forms import AuthenticationForm


class EmailAuthenticationForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": (
            "Please enter a correct E-Mail and password. "
            "Note that both fields may be case-sensitive."
        ),
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "E-Mail"
```

Treat field-label and error-message overrides as a **pair**: whenever you change one, change the other.

## Why This Matters

Django's `AuthenticationForm.get_invalid_login_error()` does:

```python
def get_invalid_login_error(self):
    return ValidationError(
        self.error_messages["invalid_login"],
        code="invalid_login",
        params={"username": self.username_field.verbose_name},
    )
```

Two different surfaces feed the rendered output:

- **Form field `label`** drives the rendered `<label>` element in the template.
- **`self.username_field.verbose_name`** — the *model field's* `verbose_name` on `AUTH_USER_MODEL` (defaults to `"username"`) — drives the `%(username)s` substitution in the error template.

Overriding the form-field label changes the first; only overriding `error_messages` (or changing the model field's `verbose_name`) changes the second. Changing the model field's `verbose_name` propagates to admin and every other consumer, which is almost always too broad — overriding `error_messages` is the targeted fix.

The `inactive` key in `error_messages` does not normally fire here: `ModelBackend.user_can_authenticate()` returns `False` for `is_active=False` users, so `authenticate()` returns `None`, which routes to `invalid_login`. Keeping a single generic message is also the right call for enumeration hardening — surfacing a distinct "inactive" message would leak account existence.

## When to Apply

- You subclass `AuthenticationForm` to relabel the username field (email-as-username flows, localised labels, custom auth UX).
- You want the error string to match the visible field label.
- Tests assert on the rendered error text — they should, because the bug is invisible without a content assertion.
- Conversely, **skip** the override if you accept Django's stock `"Please enter a correct username and password…"` wording. The substitution mechanism is fine, just verbose-name-driven.

## Examples

**Before** — label override only. Form renders with `"E-Mail"` label, error renders with `"username"`:

```python
class EmailAuthenticationForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "E-Mail"
```

Rendered error on bad credentials:

> Please enter a correct **username** and password. Note that both fields may be case-sensitive.

**After** — `error_messages` override added. Form and error both say `"E-Mail"`:

```python
class EmailAuthenticationForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": (
            "Please enter a correct E-Mail and password. "
            "Note that both fields may be case-sensitive."
        ),
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "E-Mail"
```

Rendered error:

> Please enter a correct **E-Mail** and password. Note that both fields may be case-sensitive.

**Test that catches this.** Assert on the rendered error text, not on status:

```python
GENERIC_INVALID_LOGIN = (
    "Please enter a correct E-Mail and password. "
    "Note that both fields may be case-sensitive."
)

def test_wrong_password_renders_generic_error(client, approved_user):
    response = client.post(
        "/login/",
        {"username": "anna@example.com", "password": "wrong"},
    )
    assert response.status_code == 200
    assert GENERIC_INVALID_LOGIN in response.content.decode("utf-8")
```

A 200-with-success and a 200-with-form-error are visually indistinguishable on the wire; only the body text reveals which one fired.

## Related

- Plan that surfaced this learning: `docs/plans/2026-05-18-002-feat-auth-v1-plan.md` (auth v1, U1).
- Implementation: `app/items/forms.py` (`EmailAuthenticationForm`).
- Test coverage: `app/tests/test_auth_login.py` (`test_wrong_password_renders_generic_error`, `test_unknown_email_renders_same_generic_error_as_wrong_password`, `test_inactive_user_correct_password_gets_same_generic_error`).
- Adjacent learning (different gotcha, same project): `docs/solutions/design-patterns/django-inline-formset-collision-errors-2026-05-18.md`.
