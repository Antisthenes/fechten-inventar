---
title: "feat: Item Identity v1"
type: feat
status: completed
date: 2026-05-18
origin: docs/brainstorms/item-identity-v1-requirements.md
---

# feat: Item Identity v1

## Summary

Sequence the per-piece identity foundation in four small, independently-testable units: drop `Item.quantity` and `Item.name`, introduce an `Alias` model (uppercase-normalized codes with one canonical alias per item), then layer the three views — create, detail, lookup — on top in dependency order. U1 squashes the two existing unapplied starter migrations and lands the post-`v1` schema as a single fresh `0001_initial.py`. The three new views are protected by `@login_required` as defense-in-depth even though the login UI itself is deferred to a later track.

---

## Problem Frame

The fencing inventory project is a fresh Django app whose two starter migrations have been generated but not yet applied. The starter schema models `Item` as a *type with a count* (`Item.quantity`), which the brainstorm established is the wrong shape for tracking individual physical pieces of gear. The cabinet itself already encodes identity via codes written in marker (`96/3`, `3/HR`, …), and the team wants the system to mirror that physical reality before any other work — stocktake, lending, condition tracking — builds on it. See origin: `docs/brainstorms/item-identity-v1-requirements.md`.

---

## Requirements

R-IDs trace to the origin requirements doc. Where this plan reinterprets an origin requirement, the deviation is noted inline and consolidated in the *Scope changes from origin* subsection below.

- R1. One `Item` row per physical piece. `Item.quantity` is removed; there is no quantity-greater-than-one concept.
- R2. Per-piece identity applies uniformly across all gear, including high-volume consumables.
- R3. `Item` retains `category`, `size`, `condition`, and `notes`. The canonical human-readable name is provided via the `is_canonical=True` `Alias` row; `Item.name` is removed. *This supersedes origin R3's separate `Item.name` field — confirmed in planning dialogue.*
- R4. Creating an `Item` requires `category` plus at least one alias (the first non-empty alias becomes canonical). `size`, `condition`, and `notes` are optional (condition defaults to the model default). *This supersedes origin R4's "aliases optional" framing — confirmed in planning dialogue.*
- R5. An `Item` must have at least one alias (the canonical one) and may have additional aliases. *This supersedes origin R5's "zero or more" framing — items without any alias code are not representable in v1, by design.*
- R6. Alias codes are unique across the entire inventory. Attempting to create an `Item` whose any alias code collides with an existing alias fails with an error that names the existing `Item`.
- R7. Alias codes are stored in normalized form — uppercase, whitespace-stripped. The canonical alias's stored form is also what the system displays everywhere (lists, detail page, admin). *This supersedes origin R7's "preserve original form for display" approach — confirmed in planning dialogue.*
- R8. The system provides a lookup-by-code operation: given a code, return the matching `Item` or "not found".
- R9. If a lookup code has no match, return "not found". No auto-create from a failed lookup.
- R10. When displaying an `Item`, the canonical alias's code is the primary label; all aliases are shown alongside.

**Origin flows:** F1 (Add a piece to the inventory), F2 (Find a piece by code).
**Origin acceptance examples:** AE1 (case + whitespace insensitive lookup), AE2 (creation collision error), AE3 (not-found result), AE4 (condition + notes visible together).

---

## Scope Boundaries

Carried from origin doc plus plan-local items.

- Mid-life alias operations: add a new alias after `Item` creation, remove, edit, fix typos. Deferred.
- Merging two `Item` rows that turn out to be the same physical piece. Deferred.
- Splitting one `Item` into multiple. Deferred.
- Retiring, archiving, or marking-as-lost an `Item`. Deferred.
- Type-level synonyms ("Maske" ≡ "Mask" ≡ "Helm") as a search mechanism. Out for v1.
- Future identification schemes (printed QR codes, serial numbers, RFID, NFC). Out for v1.
- Structured condition / repair tracking. The `notes` field is the v1 mechanism.
- The stocktake workflow UX itself. Separate track.
- Lending check-in / check-out UX. Separate track.
- Login / registration UI. v1 wires `@login_required` on the new views (defense-in-depth), but the actual login flow lands with the auth track.

### Scope changes from origin

The plan reinterprets four origin requirements based on dialogue. All changes are confirmed in planning and noted inline at the relevant R-row above:

- **R3 — `Item.name` column removed.** The canonical human-readable name lives on the `Alias` row flagged `is_canonical=True`, not on `Item`. Origin R3 retained `Item.name` as a separate field. See Key Technical Decisions → *Canonical name lives in the `Alias` table*.
- **R4 — Aliases are required at creation, not optional.** Origin R4 made aliases optional. Now the formset enforces `min_num=1`; the create flow rejects an `Item` with zero aliases. See Key Technical Decisions → *One canonical alias per item*.
- **R5 — Items must have at least one alias.** Origin R5 allowed zero aliases. The narrowing is intentional: every cabinet item should be lookupable by at least one code from day one.
- **R7 — Stored form is the normalized form.** Origin R7 preserved the user-entered form for display and normalized only at lookup. Now the normalized form (uppercase, whitespace-stripped) is what's stored *and* displayed. See Key Technical Decisions → *Single `code` column stores the normalized form*.

### Deferred to Follow-Up Work

- End-to-end Playwright test covering the create → lookup happy path: deferred to a small follow-up unit once the four units below land. `pytest-playwright` is already in `[dependency-groups].dev`; the browser install (`uv run playwright install chromium`) is a one-time step the user can run when picking this up.
- Canonical-alias-driven ordering of `Item` lists. v1 uses `["category", "id"]`; ordering by canonical code requires a JOIN or annotation and is deferred until the lending or stocktake track surfaces a concrete need.
- `inventory/wsgi.py` and `inventory/asgi.py` are not excluded from `coverage.run.omit`, which drags project-wide coverage below 90%. v1 sets per-file coverage targets (see U2 Verification); the omit-list change is a separate plan-local task.

---

## Context & Research

### Relevant Code and Patterns

- `app/items/models.py` — current `User`, `Category`, `Item`, `Loan`. Plan modifies `Item` and adds `Alias` alongside.
- `app/items/admin.py` — existing admin registrations follow the `@admin.register(Model)` + `list_display` / `search_fields` pattern. Plan extends this with `AliasInline` and a `save_formset` guard for collision handling.
- `app/items/urls.py` — currently lists five URL patterns (`item_list`, `item_detail`, `loan_create`, `loan_list`, `loan_return`) that point at stub views in `views.py` (each returning `HttpResponse("TODO")`). URLconf imports cleanly today. Plan removes those TODO-only patterns in U1 and re-introduces the real ones in U2/U3/U4.
- `app/items/views.py` — currently five `HttpResponse("TODO")` stubs matching the URLconf above. Plan replaces these as their corresponding views land.
- `app/items/migrations/` — already contains `0001_initial.py` (User) and `0002_category_item_loan.py` (Category, Item with quantity/name, Loan), both **unapplied** (`showmigrations` reports `[ ]`). U1 deletes both and regenerates a single fresh `0001_initial.py` carrying the post-`v1` schema.
- `app/tests/test_models.py` — existing pytest-django pattern (`@pytest.mark.django_db`, fixtures with `db`). Plan updates the `item` fixture and adds Alias tests in the same file.
- `app/tests/test_smoke.py` — pytest sanity test. Untouched.
- `app/inventory/settings.py` — `AUTH_USER_MODEL = "items.User"`, `INSTALLED_APPS` includes `items`, `tailwind`, `theme`, `django_browser_reload`. `LOGIN_URL` defaults to `/accounts/login/`. Plan does not touch settings.
- `app/pyproject.toml` — pytest config has `testpaths = ["tests"]`, `addopts = "--cov=. --cov-report=term-missing"`. Note: `--cov=.` measures project-wide coverage; the v1 success criterion is per-file (see U2 Verification).
- `app/theme/` — `django-tailwind` app. `base.html` uses the `{% tailwind_css %}` template tag from this app's `templatetags`.
- `CLAUDE.md` — project conventions: Django templates (not Jinja2), HTMX via CDN in `base.html`, Tailwind v4 utility classes in templates, German labels in user-facing strings, `on_delete=PROTECT` for FKs on domain models. **Stale note in *State of the codebase*:** the section claims `views.py` is empty and migrations have not been generated; both are inaccurate. U1 corrects this section in the same commit (see *Documentation / Operational Notes*).

### Institutional Learnings

`docs/solutions/` does not exist. No prior learnings to draw on. The decisions in this plan are good candidates for capture via `/ce-compound` after the work lands.

### External References

None used. Django 4.2 model design, inline formsets, partial unique constraints, and `@login_required` are well-documented in the official Django docs and don't warrant a research pass for this work.

---

## Key Technical Decisions

- **Canonical name lives in the `Alias` table, flagged `is_canonical=True`.** Decided in dialogue. Rationale: one source of truth for names; uniform lookup; no cross-table uniqueness gymnastics; matches the user's framing that "the canonical name might just be one of the codes."
- **Single `code` column stores the normalized form (uppercase, whitespace-stripped).** Decided in dialogue. Rationale: codes on the gear are written in uppercase; users expect uppercase output; eliminates the two-column `code` / `code_normalized` redundancy. `save()` does `self.code = self.code.strip().upper()`. Plain `unique=True` on the column.
- **One canonical alias per item, enforced by a partial unique constraint:** `UniqueConstraint(fields=["item"], condition=Q(is_canonical=True), name="one_canonical_alias_per_item")`. SQLite supports partial indexes via the `condition=` kwarg. *At-least-one* canonical is enforced in the form/view layer (formset `min_num=1` plus marking the first non-empty alias canonical).
- **Create form starts with exactly one alias row; user adds more via an "Weiteren Code hinzufügen" affordance.** Formset is configured with `extra=0` (and `min_num=1`, `validate_min=True`), so the page renders one row by default — that single row is *visibly labeled* "Hauptbezeichnung" in the template, making canonical election unambiguous. Adding additional rows is a plain template re-submit (or a small HTMX swap when a row is added). Rationale: silent "first non-empty becomes canonical" elections create surprise on mobile when a user skips a row; one visible row + explicit label removes the ambiguity without adding a radio-button UI.
- **Atomic `Item` + `Alias` creation.** Wrapped in `transaction.atomic()` in the create view. The view binds the formset against a transient `Item()` for validation, then saves the parent `ItemForm` inside the transaction, then walks `formset.forms` setting `alias.item = item` and `alias.is_canonical = (i == 0)` for the first non-empty form before saving each child alias.
- **Item creation deletes `Item.name`; `Item.__str__` returns the canonical alias's code.** Fallback to `f"Item #{pk}"` only if the canonical alias is transiently absent (e.g., admin manual editing). Production code paths always have a canonical alias.
- **`@login_required` applied to all three new views as defense-in-depth.** Decided in dialogue (security review). The login UI itself is deferred (separate track), so `LOGIN_URL`'s default destination (`/accounts/login/`) currently 404s — i.e., unauthenticated requests fail closed (redirect → 404), not open. The decorator stays in place after the auth track lands; only the destination becomes a real login page.
- **Squash the two existing unapplied migrations into a fresh `0001_initial.py`.** Decided in dialogue (feasibility review). The DB has never been migrated, so deleting the obsolete `0001_initial.py` (User-only) and `0002_category_item_loan.py` (Item with quantity/name) before generating the new `0001_initial.py` is safe and yields the clean "single migration to the post-`v1` schema" shape the plan describes. Update `CLAUDE.md`'s *State of the codebase* section in the same commit.
- **Remove the TODO-stub URL patterns from `items/urls.py` in U1.** They currently point at `HttpResponse("TODO")` views that won't ship in v1. U2 and U4 register the real `item_create` / `item_detail` / `item_lookup` patterns; the lending track adds the `loan_*` entries back when it lands.
- **U2 registers an `item_lookup_stub` URL pattern alongside `item_create` and `item_detail_stub`.** Mirrors the `item_detail_stub` pattern. Rationale: `base.html`'s nav uses `{% url 'item_lookup' %}`, which raises `NoReverseMatch` at render time if no pattern with that name is registered. The `{% if request.resolver_match %}` guard only checks the *current* request — it does not prevent `{% url %}` lookups from failing. Registering all three named patterns in U2 (two stubs + the real create view) keeps templates rendering during the U2→U3→U4 commit window. U3 replaces the detail stub; U4 replaces the lookup stub.
- **URL layout:** `/` → `item_lookup` (real in U4, stub in U2), `/items/new/` → `item_create`, `/items/<int:pk>/` → `item_detail` (real in U3, stub in U2).
- **Templates per CLAUDE.md:** `app/templates/base.html` is created in U2 and includes `{% tailwind_css %}`, the HTMX CDN script, and a small nav (Suchen / Hinzufügen) in German. Per-view templates live under `app/items/templates/items/`. A German `app/templates/404.html` lands in U3.
- **HTMX available but unused in v1.** The brainstorm and these views use plain form submits; HTMX entry points may land in future tracks (likely candidate: the "add another code" row in the create form).
- **`Item.Meta.ordering` becomes `["category", "id"]`.** Was `["category", "name"]`; without `name`, ID provides a stable secondary sort. Canonical-alias-driven ordering is deferred.
- **Form-layer collision validation, not error-message reverse-engineering.** The formset's `clean()` queries existing `Alias` rows directly to produce a precise error message ("'96/3' is already an alias for *Item …*") rather than catching `IntegrityError` and parsing the DB message. The admin inline gets the same treatment via `ItemAdmin.save_formset` so admin-side IntegrityErrors don't surface as DEBUG tracebacks.

---

## Open Questions

### Resolved During Planning

- *Where does the canonical name live?* — As a flagged `Alias`, not as `Item.name`. (See Key Technical Decisions.)
- *How is "normalized" defined?* — Uppercase + whitespace-strip. Single stored form. (See Key Technical Decisions.)
- *Does the create view require auth?* — Yes, `@login_required` as defense-in-depth. Login UI is deferred to a separate track; the decorator stays in place across that handoff.
- *What happens to the broken `loan_*` URL patterns?* — Removed in U1; re-added by the lending track when it ships its real views.
- *Where does `/` route?* — To the lookup view (the most frequent member action). U2 lands a stub; U4 lands the real view.
- *Do we squash or stack migrations?* — Squash. Delete the two unapplied starter migrations in U1 and regenerate a single fresh `0001_initial.py`.

### Deferred to Implementation

- Exact Tailwind class set for form fields and the nav. Determined while iterating in the browser during U2.
- Pagination on any list view that lands in a future unit. Not needed in v1 (no list view).
- Whether to surface the canonical alias's `code` in `__repr__` separately from `__str__`. Implementation-detail; default to "same as `__str__`" unless a reason emerges.
- Whether to add a `pre_save` signal as a safety net for `Alias` normalization if a future caller uses `bulk_create` / `update()`. Defer until a caller appears.

---

## Output Structure

The plan creates a small new template tree and a new test-per-view file set. Existing files in `app/items/` and `app/tests/` are modified rather than recreated. The two existing unapplied migrations are deleted before the new single migration is generated.

```
app/
├── items/
│   ├── forms.py                              # NEW (U2)
│   ├── models.py                             # MODIFIED (U1)
│   ├── admin.py                              # MODIFIED (U1)
│   ├── urls.py                               # MODIFIED (U1, U2, U3, U4)
│   ├── views.py                              # MODIFIED (U2, U3, U4)
│   ├── migrations/
│   │   ├── 0001_initial.py                   # DELETED then NEW (U1, squash)
│   │   └── 0002_category_item_loan.py        # DELETED (U1, squash)
│   └── templates/
│       └── items/
│           ├── item_create.html              # NEW (U2)
│           ├── item_detail.html              # NEW (U3)
│           └── item_lookup.html              # NEW (U4)
├── templates/
│   ├── base.html                             # NEW (U2)
│   └── 404.html                              # NEW (U3)
└── tests/
    ├── test_models.py                        # MODIFIED (U1)
    ├── test_item_create.py                   # NEW (U2)
    ├── test_item_detail.py                   # NEW (U3)
    └── test_item_lookup.py                   # NEW (U4)
```

---

## Implementation Units

### U1. Per-piece Item refactor, Alias model, initial migration (squash)

**Goal:** Establish the per-piece identity foundation in the data layer. Replace `Item.quantity` + `Item.name` with the per-piece + canonical-alias shape, add the `Alias` model, squash the two existing unapplied migrations into a fresh `0001_initial.py`, harden the admin inline against collision-induced 500s, and update tests so the suite passes against the new shape.

**Requirements:** R1, R2, R3, R5, R6, R7

**Dependencies:** None.

**Files:**
- Modify: `app/items/models.py`
- Modify: `app/items/admin.py`
- Modify: `app/items/urls.py`
- Modify: `app/tests/test_models.py`
- Delete: `app/items/migrations/0001_initial.py`
- Delete: `app/items/migrations/0002_category_item_loan.py`
- Create: `app/items/migrations/0001_initial.py` (via `manage.py makemigrations items` after the deletes)
- Modify: `CLAUDE.md` — update *State of the codebase* in the same commit (see *Documentation / Operational Notes*)

**Approach:**

- `models.py`:
  - Drop `Item.name`, `Item.quantity`, `Item.active_loans_count`, `Item.available_quantity`.
  - Update `Item.Meta.ordering` to `["category", "id"]`.
  - Update `Item.__str__` to return the canonical alias's `code`, with `f"Item #{self.pk}"` fallback when the canonical alias is absent.
  - Add `Alias` model:
    - `item = ForeignKey(Item, on_delete=PROTECT, related_name="aliases")`
    - `code = CharField(max_length=64, unique=True)` — stores the already-normalized form.
    - `is_canonical = BooleanField(default=False)`.
    - `class Meta`: `constraints = [UniqueConstraint(fields=["item"], condition=Q(is_canonical=True), name="one_canonical_alias_per_item")]`. Ordering `["item", "-is_canonical", "code"]` so canonical first.
    - Override `save()`: `self.code = (self.code or "").strip().upper()` before `super().save(...)`. Respect any `update_fields` kwarg callers pass.
    - `__str__`: `self.code`.
- `admin.py`:
  - Remove `name`, `quantity`, `available_quantity` from `ItemAdmin.list_display`.
  - Add a `canonical_code(self, obj)` method on `ItemAdmin` that returns `obj.aliases.filter(is_canonical=True).values_list("code", flat=True).first() or ""` and include it in `list_display`. Wire `search_fields = ["aliases__code"]`.
  - Define `AliasInline(admin.TabularInline)` with `model = Alias`, `extra = 1`, `fields = ["code", "is_canonical"]`. Add it to `ItemAdmin.inlines`.
  - Override `ItemAdmin.save_formset(self, request, form, formset, change)` to wrap `super().save_formset(...)` in `try/except IntegrityError`. On catch, surface a friendly `ValidationError` naming the colliding alias and its existing `Item` (mirroring the public-form formset's collision message). This closes the dev-only DEBUG-traceback leak when a superuser hits the partial unique constraint via the inline.
- `urls.py`:
  - Remove every existing `urlpatterns` entry — the patterns point at `HttpResponse("TODO")` stub views in `views.py` and won't ship in v1. Leave the file with an empty `urlpatterns = []` (or a placeholder comment). U2/U3/U4 add their own patterns.
- `app/tests/test_models.py`:
  - Update the `item` fixture: drop `name=` and `quantity=`; after `Item.objects.create(category=category)`, create `Alias.objects.create(item=item, code="96/3", is_canonical=True)`.
  - Delete `test_available_quantity_decreases_with_active_loans` (the properties it tests are gone).
  - Keep `test_mark_returned_closes_loan` working against the updated fixture.
  - Add new tests (see Test scenarios below).
- Migration squash sequence: `rm app/items/migrations/0001_initial.py app/items/migrations/0002_category_item_loan.py`, then `uv run python manage.py makemigrations items` (produces a single fresh `0001_initial.py` capturing the post-`v1` schema), then `uv run python manage.py migrate`. Commit the generated migration alongside the model and admin changes.

**Execution note:** Run `uv run pytest` after the model + test changes and *before* the migration regeneration. If anything is wrong in the model wiring it surfaces here without a migration file complicating the diff.

**Patterns to follow:**
- Existing `Category` and `Item` ordering conventions for `Meta.ordering`.
- Existing admin registration style (`@admin.register(...)` decorator).
- Existing pytest-django patterns in `test_models.py` (fixtures with `db`, `@pytest.mark.django_db`).

**Test scenarios:**
- *Happy path:* Creating an `Item` with one canonical `Alias` yields `str(item) == "96/3"`.
- *Happy path:* `Alias.objects.create(item=item, code="3/hr", is_canonical=False)` persists `.code == "3/HR"` (uppercase folded, no extra whitespace).
- *Happy path:* `Alias.objects.create(item=item, code="  abc-1  ", is_canonical=False)` persists `.code == "ABC-1"`.
- *Happy path:* Multiple non-canonical aliases on the same `Item` are allowed.
- *Edge case:* `str(item)` for an `Item` with no canonical alias yet falls back to `"Item #<pk>"`.
- *Error path:* Creating two `Alias` rows with codes `"3/HR"` and `"3/hr"` raises `IntegrityError` on the second save (case-folded equality enforced by the column's `unique=True`).
- *Error path:* Creating two canonical aliases on the same `Item` raises `IntegrityError` (partial unique constraint).
- *Error path — admin inline guard:* Using the Django admin test client (`Client().login(...)` as a superuser), POST a `change_item` form with two inline `Alias` rows carrying the same code. Response is the admin change page re-rendered with a form error (not a 500 traceback). Asserts `assertContains(response, "is already an alias")` and `response.status_code == 200`.
- *Integration:* `test_mark_returned_closes_loan` continues to pass with the updated `item` fixture; `Loan.mark_returned()` still closes a loan against the per-piece item.

**Verification:**
- `uv run python manage.py makemigrations items --dry-run --check` reports no further changes after the squash.
- `uv run python manage.py migrate` completes successfully against a fresh DB.
- `uv run pytest` is green.
- Coverage on `app/items/models.py` and `app/items/admin.py` ≥ 90%.

---

### U2. Item create flow (view, form, base template, URLs)

**Goal:** Implement F1 — a member opens a form, supplies category and one or more alias codes (plus optional size, condition, notes), and submits. The system creates the `Item`, marks the first alias canonical, validates uniqueness, and redirects to the item's detail URL. The project's base template lands here because this is the first user-facing view, and U2 also registers the `item_lookup_stub` and `item_detail_stub` URL patterns so `{% url %}` calls in `base.html` resolve cleanly during the U2→U4 commit window.

**Requirements:** R3, R4, R5, R6, R7

**Dependencies:** U1.

**Files:**
- Modify: `app/items/views.py`
- Create: `app/items/forms.py`
- Create: `app/templates/base.html`
- Create: `app/items/templates/items/item_create.html`
- Modify: `app/items/urls.py`
- Create: `app/tests/test_item_create.py`

**Approach:**

- `forms.py`:
  - `ItemForm(forms.ModelForm)` — fields `["category", "size", "condition", "notes"]`. Use widget `attrs` to attach Tailwind classes.
  - `AliasFormSet = inlineformset_factory(Item, Alias, fields=["code"], min_num=1, extra=0, validate_min=True, can_delete=False)`. **`extra=0`** so the form renders exactly one alias row on first load — that row is the canonical one. Additional rows are added by re-submitting with the formset's management-form total count incremented (see template note below) or, optionally later, via an HTMX swap.
  - Custom `BaseInlineFormSet` subclass overrides `clean()` to:
    1. Normalize each `code` (`.strip().upper()`); skip empty rows.
    2. Detect within-form duplicates (including whitespace-only differences that collapse under normalization) and raise a form-level `ValidationError`.
    3. Query `Alias.objects.filter(code__in=normalized_codes).exclude(item=self.instance)` and, for each hit, attach `f"'{code}' is already an alias for {hit.item}."` to the offending form (R6 / AE2).
- `views.py`:
  - `@login_required` decorator on `item_create`.
  - `item_create(request)`:
    - `GET`: instantiate `ItemForm()` and `AliasFormSet(instance=Item())` (transient unsaved parent for formset binding). Render the template.
    - `POST`:
      - Bind `item_form = ItemForm(request.POST)` and `alias_formset = AliasFormSet(request.POST, instance=Item())`.
      - If both `is_valid()`:
        - `with transaction.atomic():`
          - `item = item_form.save()`
          - Walk `alias_formset.forms`; for each form whose cleaned `code` is non-empty, build the `Alias` instance, set `alias.item = item` and `alias.is_canonical = (alias_index == 0)` where `alias_index` counts non-empty forms, then `alias.save()`.
        - `return redirect("item_detail", pk=item.pk)`.
      - Else: re-render with errors.
- `templates/base.html`:
  - HTML5 doctype, `<head>` with `{% load static tailwind_tags %}`, `{% tailwind_css %}`, HTMX from CDN (`https://unpkg.com/htmx.org@1.9.x` — pick latest stable at implementation time).
  - `<body>` with a header containing nav links: "Suchen" → `{% url 'item_lookup' %}`, "Hinzufügen" → `{% url 'item_create' %}`. **No `{% if request.resolver_match %}` guard** — both URL names are registered by U2 (stub for lookup, real for create), so `{% url %}` resolves unconditionally.
  - `{% block content %}{% endblock %}` for child templates.
- `items/templates/items/item_create.html`:
  - Extends `base.html`. Renders `ItemForm` and `AliasFormSet`. The first formset row carries a visible "Hauptbezeichnung" label so the user understands the canonical-election rule before submitting; subsequent rows (added by the user) carry no label or a "Weiterer Code" label. The template includes an "Weiteren Code hinzufügen" button below the last row that re-submits the form with the management-form `TOTAL_FORMS` incremented (or, optionally, an HTMX-swap variant — defer to implementation).
  - German UI strings: "Neues Item anlegen", "Anlegen" submit button. Show non-field errors and per-form errors clearly.
- `urls.py`:
  - Add `path("items/new/", views.item_create, name="item_create")`.
  - Add `path("items/<int:pk>/", views.item_detail_stub, name="item_detail")` and define `def item_detail_stub(request, pk): return HttpResponse(f"Item {pk} placeholder")`. U3 replaces this stub with the real view.
  - Add `path("", views.item_lookup_stub, name="item_lookup")` and define `def item_lookup_stub(request): return HttpResponse("Lookup placeholder")`. U4 replaces this stub with the real view.

**Patterns to follow:**
- Django `inlineformset_factory` with a custom `formset` class for `clean()` logic.
- Django `transaction.atomic()` for compound creates.
- Existing `@pytest.mark.django_db` style.
- `@login_required` decorator at the top of the view function.

**Test scenarios** (in `app/tests/test_item_create.py`):

All test clients log in a test user first (`client.force_login(user)` per pytest-django convention), since `@login_required` redirects anonymous requests.

- *Auth path:* Anonymous GET `/items/new/` returns 302 to `/accounts/login/?next=/items/new/` (no body assertions; just the redirect).
- *Happy path:* Authenticated GET `/items/new/` returns 200 and response contains the form (e.g., asserts `name="category"` and one formset row `name="aliases-0-code"`).
- *Happy path:* Authenticated POST with category + one alias code `"ABC-1"` creates one `Item` and one `Alias(code="ABC-1", is_canonical=True)`. Response is 302 to `/items/<pk>/`.
- *Happy path:* Authenticated POST with category + two alias codes `"ABC-1"`, `"ABC-2"` (TOTAL_FORMS=2) creates an `Item` with one canonical and one non-canonical alias, stored uppercase.
- *Edge case:* POST with input `"abc-1"` persists `code="ABC-1"` (uppercase fold via `Alias.save()`).
- *Edge case:* POST with input `"  ABC-1  "` persists `code="ABC-1"` (whitespace strip).
- *Edge case:* POST with two rows where one collapses to the other under normalization (`"abc-1"`, `"  ABC-1  "`) → 200, formset is invalid, error mentions the within-form duplicate.
- *Error path:* POST with no aliases at all (all rows blank) → 200, formset is invalid, error mentions the minimum-aliases requirement.
- *Error path:* POST with two identical codes within the same form (`"ABC-1"`, `"ABC-1"`) → 200, formset is invalid, error mentions the duplicate.
- *Error path — Covers AE2:* Pre-create an `Item` with alias `"96/3"`. Authenticated POST a new `Item` with alias `"96/3"` → 200, formset is invalid, error string contains `"96/3"` and the name of the existing `Item`.
- *Error path:* POST with missing category → 200, `ItemForm` invalid with the category error surfaced.

**Verification:**
- `uv run pytest app/tests/test_item_create.py` is green.
- `uv run pytest` overall is green.
- Per-file coverage: `app/items/forms.py`, `app/items/views.py`, `app/items/models.py` each ≥ 90% on term-missing report. (Project-wide `--cov=.` may be lower; that's a separate omit-list change tracked under *Deferred to Follow-Up Work*.)
- Manual browser check (per `CLAUDE.md` guidance to verify UI changes in a browser): with a logged-in test superuser (`createsuperuser`), start `runserver` + `tailwind start`, navigate to `/items/new/`, create an item, observe redirect to `/items/<pk>/` and the stub response. Confirm the "Hauptbezeichnung" label is visible on the first alias row and German labels render throughout.

---

### U3. Item detail view (with German 404 page)

**Goal:** Replace the U2 stub at `/items/<int:pk>/` with the real implementation: render the `Item`'s canonical name, all aliases, category, size, condition, and notes. Also add a German-language `404.html` template so missing items don't surface Django's default English 404 page.

**Requirements:** R3, R10

**Dependencies:** U1, U2.

**Files:**
- Modify: `app/items/views.py`
- Create: `app/items/templates/items/item_detail.html`
- Create: `app/templates/404.html`
- Modify (optional, no URL change): `app/items/urls.py` only if removing the stub view import.
- Create: `app/tests/test_item_detail.py`

**Approach:**

- `views.py`:
  - `@login_required` decorator on `item_detail`.
  - Replace `item_detail_stub` with `item_detail(request, pk)`:
    - `item = get_object_or_404(Item.objects.prefetch_related("aliases"), pk=pk)`.
    - Render `items/item_detail.html` with `{"item": item, "aliases": item.aliases.all(), "canonical": item.aliases.filter(is_canonical=True).first()}`.
- `items/templates/items/item_detail.html`:
  - Extends `base.html`. Sections:
    - Heading: canonical alias's `code` (large, prominent). If absent, fall back to `Item #<pk>`.
    - List of aliases (separating canonical visually, e.g., bold or a star — but no Tailwind class assertions in tests).
    - Category, size, condition, notes (each labeled in German).
    - Notes shown unconditionally next to condition so AE4 (repair detail visible alongside condition) holds.
- `templates/404.html`:
  - Extends `base.html`. German message: e.g., *"Item nicht gefunden"* as heading and *"Das gesuchte Item existiert nicht oder wurde entfernt."* with a link back to `/` ("Zur Suche").
  - Django auto-discovers `templates/404.html` when `DEBUG=False`; in dev (`DEBUG=True`) the debug page still shows. This is fine — the template is in place for the eventual non-dev posture.
- `urls.py`:
  - No URL change. The named pattern `item_detail` exists from U2.

**Patterns to follow:**
- `get_object_or_404` + `prefetch_related` for the canonical detail view pattern.
- Existing German UI label conventions (CLAUDE.md).

**Test scenarios** (in `app/tests/test_item_detail.py`):

All tests log in a test user first since `@login_required` is now on the detail view.

- *Auth path:* Anonymous GET `/items/<pk>/` returns 302 to `/accounts/login/?next=...`.
- *Happy path:* Authenticated GET `/items/<pk>/` for an existing item returns 200 and the response body contains the canonical alias code.
- *Happy path:* Response body contains every alias code (canonical and non-canonical).
- *Happy path:* Response body contains the item's category name, size, and condition label.
- *Error path:* Authenticated GET `/items/9999/` (no such item) returns 404.
- *404 template:* With `DEBUG=False` (override via `@override_settings`), the 404 response contains the German string `"Item nicht gefunden"`.
- *Integration — Covers AE4:* Create an `Item` with `condition="poor"` and `notes="Reißverschluss klemmt"`. Authenticated GET its detail page; response contains both the condition label ("Schlecht") and the notes string.
- *Edge case:* An `Item` whose canonical alias is the only alias renders cleanly (no empty list, no double-render).

**Verification:**
- `uv run pytest app/tests/test_item_detail.py` is green.
- Manual browser check: navigate via the redirect from U2's create flow, observe the detail page rendering with German labels.

---

### U4. Item lookup view (homepage)

**Goal:** Implement F2 — at `/`, a member sees a single input field and a submit button. Typing any alias code (in any case, with surrounding whitespace) and submitting either redirects to the matching item's detail page or shows a "nicht gefunden" message inline. U4 replaces the `item_lookup_stub` registered in U2 with the real view.

**Requirements:** R7, R8, R9

**Dependencies:** U1, U2, U3.

**Files:**
- Modify: `app/items/views.py`
- Modify: `app/items/forms.py` (add `AliasLookupForm`)
- Create: `app/items/templates/items/item_lookup.html`
- Modify: `app/items/urls.py` (replace the stub registration)
- Create: `app/tests/test_item_lookup.py`

**Approach:**

- `forms.py`:
  - Add `AliasLookupForm(forms.Form)` with one field: `code = forms.CharField(max_length=64, label="Code")`. Tailwind classes via widget attrs.
- `views.py`:
  - `@login_required` decorator on `item_lookup`.
  - Replace `item_lookup_stub` with `item_lookup(request)`:
    - Discriminate state on **presence of the `code` key in `request.GET`** (not on truthiness of the value):
      - `"code" not in request.GET`: initial page load. Render the form unbound; no result and no validation message.
      - `"code" in request.GET`: a form submission happened. Normalize `request.GET["code"].strip().upper()`. If the normalized value is empty: render the bound form with a "bitte einen Code eingeben" message. If non-empty: query `Alias.objects.filter(code=normalized).select_related("item").first()`. If found: `redirect("item_detail", pk=alias.item.pk)`. If not found: render the lookup template with the bound form and a `not_found` flag on the context.
- `items/templates/items/item_lookup.html`:
  - Extends `base.html`. Form posts via GET so the URL retains the search (bookmarkable / shareable). German labels: "Code", "Suchen", "Kein Item mit diesem Code gefunden." The form uses `method="get"` so the resulting URL is `/?code=<input>`.
  - When `not_found` is set, render the message visibly above or below the form (no Tailwind class assertions in tests).
  - Back-navigation behavior is unspecified at this point — see *Deferred / Open Questions* below.
- `urls.py`:
  - Replace the `item_lookup_stub` registration with the real view: `path("", views.item_lookup, name="item_lookup")`. The name stays the same so existing `{% url 'item_lookup' %}` references in `base.html` keep working.

**Patterns to follow:**
- GET-form pattern for shareable search URLs.
- `select_related` to avoid an extra query when redirecting via the alias's item.
- `"code" in request.GET` discrimination — distinct from `request.GET.get("code")`, which collapses absent and empty into the same falsy value.

**Test scenarios** (in `app/tests/test_item_lookup.py`):

All tests log in a test user first.

- *Auth path:* Anonymous GET `/` returns 302 to `/accounts/login/?next=/`.
- *Happy path — initial load:* Authenticated GET `/` (no `code` key) returns 200 with the form, no `not_found` message, no "bitte einen Code eingeben" message.
- *Happy path:* Pre-create an item with alias `"96/3"`. GET `/?code=96/3` returns 302 redirect to `/items/<pk>/`.
- *Happy path — Covers AE1:* GET `/?code=%20%203%2Fhr%20%20` (URL-encoded `"  3/hr  "`) for an item whose canonical alias is `"3/HR"` redirects to that item's detail.
- *Edge case — empty submission:* GET `/?code=` (key present, value empty) returns 200 with the "bitte einen Code eingeben" message; no redirect.
- *Edge case — initial load vs empty submission:* GET `/` (no key) does *not* show the "bitte einen Code eingeben" message; GET `/?code=` *does* show it.
- *Edge case:* GET `/?code=abc-1` for an item whose alias is stored as `"ABC-1"` returns the redirect.
- *Error path — Covers AE3:* GET `/?code=xyz-99` when no alias `"XYZ-99"` exists returns 200 with the "nicht gefunden" message visible. Crucially: no new `Item` or `Alias` row is created (assert `Item.objects.count()` and `Alias.objects.count()` are unchanged).
- *Edge case:* The lookup is purely a read — a successful lookup does *not* mutate any row (assert via timestamps or count).

**Verification:**
- `uv run pytest app/tests/test_item_lookup.py` is green.
- Manual browser check: visit `/`, type a known code in mixed case with extra whitespace, confirm redirect to the right detail page. Then try an unknown code and confirm the "nicht gefunden" message appears in place.

---

## System-Wide Impact

- **Interaction graph:** New views are independent of existing infrastructure aside from the `items` app. No callbacks or signals are introduced. Admin gains an inline and a `save_formset` guard; both are auto-discovered and do not affect existing admin behavior.
- **Error propagation:** Form-layer validation (`AliasFormSet.clean`) catches alias collisions before they reach the database, so users see *"'96/3' is already an alias for ..."* rather than a 500. `IntegrityError` is also caught at the admin-inline boundary by `ItemAdmin.save_formset`, so superuser admin edits don't leak DEBUG tracebacks on collision. `IntegrityError` only surfaces as a 500 if both the form guard and the admin guard are bypassed (e.g., direct ORM calls via `manage.py shell`); that's acceptable for v1.
- **State lifecycle risks:** Item + alias creation is atomic. There is no partial-write window where an `Item` exists without aliases. The partial unique constraint cannot be deferred on SQLite, so the create flow must save the `Item` row first and the canonical `Alias` second; this is safe inside a single transaction.
- **API surface parity:** No HTTP API parity to maintain. No JSON endpoints. No external consumers.
- **Integration coverage:** The create → detail → lookup chain is covered end-to-end by unit tests across U2/U3/U4. A Playwright happy-path test is in *Deferred to Follow-Up Work*.
- **Auth posture:** All three new views require authentication. Unauthenticated requests redirect to `LOGIN_URL` (default `/accounts/login/`), which 404s until the auth track lands. This is a deliberate fail-closed posture, not a gap.
- **Unchanged invariants:** `User`, `Category`, and `Loan` models are unchanged. `Loan.item_id` still points at `Item.id`; the per-piece refactor does not break existing `Loan` rows because none exist yet (no migration has been applied). `Loan.mark_returned()` continues to work. The custom `User` model remains `AUTH_USER_MODEL`. Tailwind theme app is untouched.

---

## Risks & Dependencies

| Risk | Mitigation |
|------|------------|
| `Alias.save()` override is bypassed by `bulk_create` or `update()`, leading to un-normalized data. | Add a model-level note in the docstring. v1 has no `bulk_create` callers; surface this as a learning for future units. Optionally, a `pre_save` signal could enforce normalization defensively — deferred unless a bypass appears. |
| Partial unique constraint (`condition=Q(is_canonical=True)`) requires a backend that supports partial indexes. SQLite (3.8+) and PostgreSQL both support this. | Project uses SQLite per `CLAUDE.md`; constraint works. Documented here so a future Postgres migration is informed. |
| The migration squash deletes two unapplied migration files. If a contributor has already run `migrate` against these locally (in their own environment), their DB state diverges from the squashed migration. | The squash is the first migration to be applied in any environment, by design — the `[ ]` state in `showmigrations` confirms nothing has been applied. If a contributor ran `migrate` ahead of time, they should `migrate items zero --fake` then re-apply the squashed `0001_initial.py`. Document this caveat in the U1 commit message. |
| The Tailwind binary must be downloaded before any template renders styled output (`manage.py tailwind install`). New contributors hitting U2 without this step see unstyled forms. | Already covered in `CLAUDE.md`. Plan references it under U2 verification. |
| `@login_required` redirects unauthenticated requests to `/accounts/login/`, which 404s until the auth track lands. A reviewer who doesn't read the Auth-posture note in System-Wide Impact may mistake this for a bug. | Documented explicitly in Key Technical Decisions, System-Wide Impact, and Open Questions. The fail-closed posture is intentional. |
| `base.html` references `{% url 'item_lookup' %}`; the URL name must be registered before any view extending `base.html` renders. | U2 registers `item_lookup_stub` under that name in the same commit as `base.html`. U4 replaces the stub with the real view. No window where the name is unresolved while `base.html` is in use. |

---

## Documentation / Operational Notes

- `CLAUDE.md`'s *State of the codebase* section currently says: *"Views are not yet implemented — `items/views.py` is empty but `items/urls.py` already imports `item_list`, `item_detail`, `loan_create`, `loan_list`, `loan_return`. Until those exist, `makemigrations` and `runserver` will fail at import time. First migration has not been run."* This is inaccurate today (views.py has TODO stubs; URLconf imports cleanly; two migrations have been generated but not applied). Update the section in the same commit as U1 to reflect the new post-squash, post-U1 state: *the squashed initial migration exists and has been applied, the three new views are wired across U2/U3/U4, `@login_required` is in place, login UI / lending UX are still pending.*
- `STRATEGY.md` lists "Item identity" as the first track. After U4 lands, this track's foundation is complete; future iteration (mid-life edits, merge, retire) becomes the natural next slice. No `STRATEGY.md` update needed yet.
- No deployment, monitoring, or rollout concerns. Local development only at this stage. Auth track must land before any non-localhost deployment (see *@login_required* in Key Technical Decisions).

---

## Sources & References

- **Origin document:** `docs/brainstorms/item-identity-v1-requirements.md`
- **Strategy context:** `STRATEGY.md` (Item identity is track #1)
- **Project conventions:** `CLAUDE.md`
- Related code:
  - `app/items/models.py`
  - `app/items/admin.py`
  - `app/items/urls.py`
  - `app/items/views.py`
  - `app/items/migrations/0001_initial.py` (to be deleted in U1)
  - `app/items/migrations/0002_category_item_loan.py` (to be deleted in U1)
  - `app/tests/test_models.py`
  - `app/inventory/settings.py`
- External docs: Django 4.2 official documentation for `inlineformset_factory`, `UniqueConstraint(condition=...)`, `transaction.atomic()`, and `@login_required`. No URLs pinned; consult at implementation time if syntax questions arise.

---

## Deferred / Open Questions

### From 2026-05-18 review

- **U4 lookup view — back-navigation behavior on detail-page back-press.** After a successful lookup → redirect to detail → user presses back, the browser returns to `/?code=…` which re-evaluates and redirects to detail again. This is correct idempotent behavior, but some mobile browsers (notably Safari iOS) surface this as a redirect-loop warning. Open question: should U4 detect this case (e.g., via a `Referer` check or a session flag) and short-circuit the re-redirect, render the lookup form bound with the prior query, or accept the loop warning as a known v1 trade-off? No blocking impact on U4 implementation — pick a default during U4 browser iteration and document the choice in the commit.
