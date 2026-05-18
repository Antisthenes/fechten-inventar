---
title: Surfacing per-row collision errors in Django inline formsets
date: 2026-05-18
category: design-patterns
module: items
problem_type: design_pattern
component: rails_view
severity: low
applies_when:
  - "Using inlineformset_factory with a unique=True field on the child model"
  - "Wanting a per-row, user-readable collision message that names the other row or parent involved"
  - "Pattern applies identically in custom views and in admin.TabularInline"
  - "Skip the override if Django's stock 'X with this Code already exists.' is good enough"
tags: [django, forms, inlineformset, admin-inline, validation, framework-gotcha]
---

# Surfacing per-row collision errors in Django inline formsets

## Context

Django's `inlineformset_factory` is the standard mechanism for editing a parent model together with its children on one page — both in custom views and in the Django admin via `admin.TabularInline`. When the child model has a `unique=True` field (an alias code, a slug, an external ID, …), the obvious places to validate collisions — `ModelAdmin.save_formset()` in the admin, or a naive `formset.clean()` override — silently fail to surface a rich, user-readable message. Three interlocking Django internals make the "obvious" code path drop the friendly error on the floor, leaving users with either Django's stock English message, no error at all, or a 500. The fix is a small, repeatable shape for the formset's `clean()` that the admin inline and a custom view share verbatim.

## Guidance

Put the collision check in a `BaseInlineFormSet.clean()` override and (a) swallow the `ValidationError` that `super().clean()` raises on within-formset duplicates, (b) read raw values from `form.data`, not `form.cleaned_data`, and (c) attach per-row errors with `form.add_error("field", msg)`. Wire that formset class onto the factory via `formset=...`, and use the same class as the admin inline's `formset = ...`.

```python
from django import forms
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet, inlineformset_factory


class AliasBaseInlineFormSet(BaseInlineFormSet):
    """Collision-aware formset. Reads codes from form.data so collision
    messages still attach when the field's unique check has stripped
    `code` from cleaned_data."""

    def clean(self):
        try:
            super().clean()
        except ValidationError:
            # super().clean() -> validate_unique() raises on within-formset
            # duplicates. Swallow so our richer per-form errors below land;
            # the formset stays invalid via those add_error calls.
            pass

        rows = []
        for form in self.forms:
            cleaned = getattr(form, "cleaned_data", None) or {}
            if cleaned.get("DELETE", False):
                continue
            if not form.is_bound:
                continue
            raw = form.data.get(form.add_prefix("code"), "")
            code = raw.strip().upper()
            if not code:
                continue
            rows.append((form, code))

        seen = {}
        for form, code in rows:
            if code in seen:
                form.add_error("code", f"'{code}' is already in this form.")
            else:
                seen[code] = form

        codes = list({c for _, c in rows})
        colliding_qs = Alias.objects.filter(code__in=codes).select_related("item")
        if self.instance.pk is not None:
            colliding_qs = colliding_qs.exclude(item=self.instance)
        for hit in colliding_qs:
            for form, code in rows:
                if code == hit.code:
                    form.add_error(
                        "code",
                        f"'{hit.code}' is already an alias for {hit.item}.",
                    )


AliasFormSet = inlineformset_factory(
    Item, Alias, fields=["code"],
    formset=AliasBaseInlineFormSet,
    min_num=1, extra=0, validate_min=True, can_delete=False,
)
```

Admin parity is a single line — the admin inline reuses the same formset class so both surfaces produce identical messages:

```python
class AliasInline(admin.TabularInline):
    model = Alias
    extra = 1
    fields = ["code", "is_canonical"]
    formset = AliasBaseInlineFormSet
```

## Why This Matters

Each gotcha maps to a specific point in Django's form lifecycle.

1. **`form.cleaned_data` loses the field that failed `validate_unique`.** When a `ModelForm`'s `_post_clean()` runs `validate_unique()` and a row collides, Django **deletes the offending field from `form.cleaned_data`** before the formset-level `clean()` runs. Code that later reads `cleaned_data["code"]` sees nothing, and a richer `form.add_error("code", …)` has no value to anchor against. Reading `form.data.get(form.add_prefix("code"), "")` bypasses this because raw POST data is untouched.

2. **`BaseModelFormSet.clean()` raises `ValidationError` from `validate_unique`.** It runs `validate_unique()` across the formset and **raises** the moment it sees two rows sharing a unique-field value. An unwrapped `super().clean()` short-circuits the rest of your override, so your custom `add_error` calls never run. Wrapping it in `try/except ValidationError: pass` lets your richer per-row messages attach; the formset still becomes invalid via those errors, so nothing is saved.

3. **`ModelAdmin.save_formset()` is too late.** A common recipe says "wrap `super().save_formset(...)` in `try/except IntegrityError` and raise a friendly `ValidationError`". The admin catches the exception (no 500), but the friendly message never reaches the rendered page — users see Django's stock `"Alias with this Code already exists."` instead of whatever string you raised. Validation has to live in `clean()`, before the save attempt, so the admin's standard form-error rendering picks the messages up.

Without all three pieces in place: the admin leaks a 500 in DEBUG, or users see a generic English message with no hint about *which* row collided with *which* existing entity, or your override runs but its messages are silently swallowed by the unwrapped `super().clean()`.

## When to Apply

- You have an `inlineformset_factory` with a `unique=True` field on the child model and want a collision message that names the *other* row or parent involved.
- The formset is mounted in a custom view (`MyFormSet(request.POST, instance=...)`) or in `admin.TabularInline.formset = ...`. The same class works in both places.
- You want errors to appear per-row (on the offending child form), not as a single non-field error at the top.
- Conversely, when Django's stock `"X with this Code already exists."` message is acceptable, **skip the override entirely** — the built-in `validate_unique` flow handles it without ceremony.

## Examples

**Before / after, from the user's perspective.**

Without the override, submitting two rows with the same code surfaces `"Please correct the duplicate data for code."` (a non-form error) plus a generic `__all__` error on the second row. With the override, the second row shows `"'96/3' is already in this form."` directly under the colliding input.

When a row's code matches an existing alias on a *different* item, the unmodified stock message is `"Alias with this Code already exists."` — informative but unhelpful for finding the conflict. The override surfaces `"'96/3' is already an alias for <other item>."` which names the conflicting entity and tells the user where to look.

**Why two list-comprehensions over `form.data`, not one over `cleaned_data`.** A naive version that reads from `cleaned_data` works for the *cross-formset DB collision* case (because the per-form unique check hasn't fired yet) but silently fails for the *within-formset duplicate* case (because the second row's `code` field has been stripped). Reading from `form.data` makes both paths work the same way.

## Related

- Plan that surfaced this learning: `docs/plans/2026-05-18-001-feat-item-identity-v1-plan.md` (item-identity v1, U1 + U2).
- Implementation: `app/items/forms.py` (`AliasBaseInlineFormSet`) and `app/items/admin.py` (`AliasInlineFormSet`).
- Test coverage: `app/tests/test_item_create.py` (within-form dup + cross-item collision), `app/tests/test_models.py::test_admin_inline_collision_renders_form_error_not_500`.
