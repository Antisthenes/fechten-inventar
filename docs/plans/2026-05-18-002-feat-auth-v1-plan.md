---
title: "feat: Authentication v1 (signup + admin approval, no email)"
type: feat
status: completed
date: 2026-05-18
origin: docs/brainstorms/auth-v1-requirements.md
---

# feat: Authentication v1 (signup + admin approval, no email)

## Summary

Wire up the smallest functional auth surface using stock `django.contrib.auth`: a project-level login template, a POST-only logout in `base.html`, a DB-level email-uniqueness migration on `User`, a public signup flow that creates `is_active=False` users, and a custom `UserAdmin` so app admins can spot and approve pending signups. No new Django app, no new dependencies, no email of any kind. A separate deploy-hardening plan (covering `DEBUG=False`, `SECRET_KEY` rotation, `ALLOWED_HOSTS`, cookie/HSTS flags) is a prerequisite for first public deploy — this plan delivers the auth behavior, not the hardened settings.

---

## Problem Frame

Login URLs are wired in `app/inventory/urls.py` and `@login_required` on the v1 item views fails closed — but `app/templates/registration/login.html` doesn't exist, so any login attempt 500s today. There is no signup view, no logout chrome, and `User.email` is not unique. Origin doc carries the full pain narrative.

---

## Requirements

All requirements trace to `docs/brainstorms/auth-v1-requirements.md`. R-IDs in this plan match origin R-IDs verbatim.

- R1, R2, R3, R5, R6 covered by **U4** (signup form + view + templates + URLs).
- R4 covered by **U4** (creates users with `is_active=False`) **and U1** (login-side enforcement that inactive users cannot log in, via `ModelBackend.user_can_authenticate`).
- R7, R8, R9 covered by **U1** (login template + `EmailAuthenticationForm` subclass + redirect via stock `LoginView`).
- R10 covered by **U2** (logout chrome in `base.html`).
- R11–R13 covered by **U5** (custom `UserAdmin`).
- R14 covered by **U4** (signup form's `save()` sets `username` from email).
- R15 — no work needed in this plan; lending/stocktake attribution already uses `request.user` per existing convention.
- R16 covered by **U1, U4** (templates extend `base.html`, Tailwind classes match existing item templates).
- R17 — no work needed; standard form submits used throughout.

**Origin actors:** A1 (Prospective member), A2 (Approved member), A3 (App admin)
**Origin flows:** F1 (Sign up and wait for approval), F2 (Log in), F3 (Log out)
**Origin acceptance examples:** AE1 (covers R3, R8), AE2 (covers R4, R7, R8), AE3 (covers R4, R5, R11)

---

## Scope Boundaries

Carried verbatim from origin (`docs/brainstorms/auth-v1-requirements.md`):

- Any kind of email sending: notifications, approval notices, password reset, email verification
- Self-serve password reset, password change, account-edit page
- 2FA, social login, university SSO
- Rate limiting, captcha, brute-force lockout
- Soft-delete or archive of users; deactivation UX beyond toggling `is_active`
- Audit log of approval or login events
- Bulk-approval UI or in-app signup-queue page
- Custom `AbstractBaseUser` migration — `AbstractUser` with auto-derived username stays

Plan-local additions:

- Hardening session/cookie security settings (`SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_HSTS_*`) — deploy-time configuration, not v1 plan-time
- Introducing a project-wide `conftest.py` — existing tests use per-file fixtures; this plan continues that pattern

---

## Context & Research

### Relevant Code and Patterns

- `app/inventory/settings.py` — `AUTH_USER_MODEL = "items.User"`, `LOGIN_URL = "/login/"`, `LOGIN_REDIRECT_URL = "/"`, stock `AUTH_PASSWORD_VALIDATORS`. No `LOGOUT_REDIRECT_URL` yet.
- `app/inventory/urls.py` — already wires `LoginView` at `/login/` (with `template_name="registration/login.html"`) and `LogoutView` at `/logout/`.
- `app/items/models.py` — `class User(AbstractUser): pass`. `email` is non-unique by default (inherited).
- `app/items/admin.py` — `admin.site.register(User, UserAdmin)` (stock Django `UserAdmin`).
- `app/items/views.py`, `app/items/urls.py` — FBV style, snake-case URL names, lowercase. Existing pattern: `@login_required` + `render(request, "items/foo.html", ctx)`.
- `app/items/forms.py` — plain `forms.ModelForm` with a shared `INPUT_CLASSES` constant and per-field `widgets={..."class": INPUT_CLASSES}`. No crispy-forms.
- `app/templates/base.html` — German `lang="de"`; `{% block title %}` and `{% block content %}`; header uses `border-b border-gray-200 bg-white`; main wrapper is `mx-auto max-w-3xl px-4 py-8`. Nav links currently shown unconditionally.
- `app/items/templates/items/item_create.html` — canonical form template idiom: `<form method="post" class="space-y-6" novalidate>`, `{% csrf_token %}`, per-field label + `{{ field }}` + red error block. Non-field errors in a red panel. Submit button: `rounded bg-blue-600 px-4 py-2 text-white hover:bg-blue-700`. German copy (`Anlegen`, `Hauptbezeichnung`).
- `app/tests/test_item_*.py` — per-file `@pytest.fixture` (no `conftest.py`); URL-constant module vars; `client.force_login(user)`; assertions on response content bytes and DB state. **Never** asserts Tailwind classes (per repo preference).

### Institutional Learnings

- `docs/solutions/design-patterns/django-inline-formset-collision-errors-2026-05-18.md` — adjacent only. Not load-bearing here; the signup form is a flat `ModelForm`, not an inline formset. Skip the custom-uniqueness-message override — stock Django wording is acceptable per origin R3.
- No prior solutions cover Django auth, `AbstractUser` email-as-username, `is_active` gating, or pytest-django auth patterns. Treat as greenfield from a learnings perspective; candidate area for `/ce-compound` after landing.

### External References

None used. Local patterns are strong; origin doc locks in the security-relevant decisions (user enumeration, no email, admin gate).

---

## Key Technical Decisions

- **Email uniqueness enforced at the DB level via a one-field migration.** Form-level validation alone has a TOCTOU race window; DB-level is the canonical fix. Migration is cheap because the app has not yet deployed — no production rows to backfill. Becomes `items/migrations/0002_user_email_unique.py` on top of the squashed `0001_initial`.
- **Username is auto-set from `email` inside `SignupForm.save()`**, not via a model `save()` override or signal. Keeps Django admin's stock user-create flow unaffected (admins can still create users with arbitrary usernames via admin's `UserCreationForm`). Email-as-username applies only to the public signup path. Truncate to 150 chars defensively, though real-world emails fit. Trade-off accepted: admin-created users (rare; mostly first-deploy colleague-admin bootstrap) can have `username != email` and would then have to log in by typing the username, not the email. Documented as a convention in `items/admin.py` rather than enforced — see U5 Approach.
- **Logout is a POST form in `base.html`**, shown only when `{% if user.is_authenticated %}`. Django 6 removed GET logout, so a `<a href="{% url 'logout' %}">` would 405. Add `LOGOUT_REDIRECT_URL = "/login/"` to settings.
- **Auth code lives in the existing `items/` app.** A new `accounts/` app would add boilerplate (apps.py, init, registration) for ~50 lines of code that already conceptually belong with `User`. Auth templates go in project-level `app/templates/registration/` matching Django's `LoginView` default.
- **Custom `UserAdmin` subclass replaces the stock registration.** Adds `is_active` to `list_filter` and an `email`/`first_name`/`last_name`/`date_joined`/`is_active` `list_display`. Inherits everything else from Django's stock `UserAdmin` so superuser creation, password hashing, and permissions still work.
- **Failed-login disambiguation is delegated to Django.** `ModelBackend.user_can_authenticate` already silently rejects `is_active=False` users, and `AuthenticationForm` returns its single generic `invalid_login` message. No custom code needed to satisfy R8.
- **Signup form intentionally leaks email existence** (origin R3 / AE1: "this email is already registered" is the required wording on duplicates). This is a deliberate trade-off, not an oversight: the small-private-club threat model uses in-person / out-of-band verification as the real gate, the member set is small enough that an enumerator gains little, and origin chose visitor clarity over enumeration hardening. Login remains enumeration-hardened (one generic error for every failure mode). If the threat model changes — public deploy with adversaries who care, or growth past flat-club scale — reopen `ce-brainstorm` to revisit R3 before re-hardening here.
- **German UI copy throughout** (`Anmelden`, `Registrieren`, `Abmelden`, `Konto wird geprüft`, `Passwort`, etc.) matching the existing item templates.
- **Sequencing is UX-first, not risk-first.** U1 (login template) lands before U3 (migration) so the visible 500 on `/login/` clears as soon as possible. The risk-first alternative (U3 → U1 → U2 → U4 → U5) was considered but rejected because PF1's `RunPython` backfill makes U3 self-healing on teammate DBs, neutralizing most of the sequencing-risk argument. The remaining trade-off — U1 + U2 land against a not-yet-migrated User model — is harmless because neither unit touches the email field.

---

## Open Questions

### Resolved During Planning

- **R2/R7 — Email uniqueness at model vs form level?** Resolved: DB-level via migration. See Key Technical Decisions.
- **R10 — Where logout lives in chrome?** Resolved: POST form in `base.html` header, gated on `user.is_authenticated`.
- **R14 — Exact username-sync mechanism?** Resolved: `SignupForm.save()` sets `user.username = user.email[:150]` before persisting.

### Deferred to Implementation

- **Display-name fallback when `first_name`/`last_name` are blank.** Existing `@login_required` views don't render the user's name anywhere yet; the question only becomes concrete when a template needs it. Defer to whichever future unit first surfaces a logged-in user's name (likely a stocktake or lending unit).

---

## Implementation Units

### U1. Project-level login template

**Goal:** Create `app/templates/registration/login.html` so the existing `LoginView` stops 500ing and approved members can log in. Style with Tailwind, extend `base.html`, German copy.

**Requirements:** R4 (login-side enforcement), R7, R8, R9, R16, R17

**Dependencies:** None

**Files:**
- Create: `app/templates/registration/login.html`
- Modify: `app/items/forms.py` (add `EmailAuthenticationForm`)
- Modify: `app/inventory/urls.py` (pass `authentication_form=EmailAuthenticationForm` to `LoginView.as_view(...)`)
- Test: `app/tests/test_auth_login.py`

**Approach:**
- Extend `base.html`; use the existing form idiom from `app/items/templates/items/item_create.html` (`class="space-y-6"`, per-field label + field + error block, non-field-error red panel).
- Subclass `AuthenticationForm` as `EmailAuthenticationForm` in `items/forms.py`: in `__init__`, set `self.fields["username"].label = "E-Mail"` and apply `INPUT_CLASSES` to both widgets. The underlying field name stays `username` (Django's `AuthenticationForm` reads `username`-keyed POST data and looks it up via `User.USERNAME_FIELD`, which stays `"username"`; since signup sets `username=email`, looking up by the typed email value works as-is). Wire via `LoginView.as_view(template_name=..., authentication_form=EmailAuthenticationForm)` in `inventory/urls.py`. Keeps the label override in Python (visible, testable) rather than scattered across the template.
- Include a "Noch kein Konto? Registrieren" link to the signup URL added in U4, placed under the submit button. Distinct from U4's "Registrieren" page heading and "Konto anlegen" submit button so the three surfaces don't reuse the same string.
- No HTMX. Standard POST submit.

**Patterns to follow:**
- `app/items/templates/items/item_create.html` form structure.
- Submit button class string identical to existing item templates.

**Test scenarios:**
- Happy path — `client.post("/login/", {"username": "anna@example.com", "password": "..."})` for an `is_active=True` user redirects to `LOGIN_REDIRECT_URL` (`/`). Verifies the **post-approval login leg of AE3** (the full signup → approve → log-in path is exercised end-to-end in U5; U1's test verifies only the login step in isolation).
- Edge — `GET /login/` returns 200 and the response body contains the German label "Anmelden" and the field label "E-Mail" (verifies the form subclass is actually wired in `urls.py`, not just the template).
- Error — wrong password for an existing approved user → 200, form re-rendered, response body contains the single generic invalid-credentials error.
- Error — unknown email → 200, response body contains the same generic error as wrong-password case (string equality between the two error responses). **Covers AE1** (login half).
- Error — `is_active=False` user with correct password → same generic error, same string as the two cases above. **Covers AE2** (login-side half — the signup-side half is verified in U4).
- Behavior — response body contains a link to the signup URL with the CTA text "Noch kein Konto? Registrieren".

**Verification:**
- `uv run python manage.py runserver` then visiting `/login/` renders without 500.
- All login tests pass under `uv run pytest app/tests/test_auth_login.py`.

---

### U2. Logout in `base.html` chrome

**Goal:** Add a POST logout form to `base.html`, visible only for authenticated users. Configure `LOGOUT_REDIRECT_URL`.

**Requirements:** R10, R16

**Dependencies:** U1 (login page must exist to be the post-logout destination)

**Files:**
- Modify: `app/templates/base.html`
- Modify: `app/inventory/settings.py`
- Test: `app/tests/test_auth_logout.py`

**Approach:**
- Gate **all** nav elements that link to `@login_required` views (item list, item create, etc.) plus the logout form on `{% if user.is_authenticated %}`. Only the site title and brand stay visible to anonymous users, so the login page itself does not look broken and visitors don't see links that would just bounce them back to login.
- Logout button is a `<button type="submit">` inside a `<form method="post" action="{% url 'logout' %}">{% csrf_token %}…</form>`. Style to match the existing nav link classes (`text-sm hover:underline`).
- Set `LOGOUT_REDIRECT_URL = "/login/"` in `inventory/settings.py`.

**Patterns to follow:**
- Existing nav link classes in `base.html`.

**Test scenarios:**
- Behavior — anonymous `client.get("/")` follows the redirect chain and the rendered login page does not contain "Abmelden" / a logout form.
- Behavior — anonymous-rendered login page does not contain a link to any `@login_required` URL (assert `href="/items/"`-style substrings are absent — pick one or two known gated URLs to check).
- Behavior — `client.force_login(user)` then `client.get("/")` (or another logged-in page) response contains "Abmelden".
- Happy path — `client.force_login(user)` then `client.post("/logout/")` returns a redirect to `/login/` and the session is cleared (subsequent `client.get` on a `@login_required` view redirects to login). **Covers F3.**
- Edge — `client.get("/logout/")` returns 405 in Django 6 (the test pins this behavior so a future regression caught).

**Verification:**
- Logged-in user can click "Abmelden", lands on the login page, and is no longer authenticated.

---

### U3. Email-uniqueness migration on `User`

**Goal:** Add a one-field migration making `User.email` unique at the database level. Prerequisite for the signup flow's R3 guarantee.

**Requirements:** R3 (foundational)

**Dependencies:** None

**Files:**
- Modify: `app/items/models.py` (set `email = models.EmailField(unique=True)`; explicit field overriding `AbstractUser`'s)
- Create: `app/items/migrations/0002_user_email_unique.py` (via `makemigrations`)
- Test: `app/tests/test_user_model.py`

**Approach:**
- Add `email = models.EmailField(unique=True)` to `User`, matching the simplicity of the existing `User(AbstractUser): pass` style (no i18n marker — not used elsewhere in this app).
- Generate the migration with `uv run python manage.py makemigrations items`. The auto-generated migration is a single `AlterField`. Before applying, prepend a data migration step (`RunPython`) that backfills any `email = ""` row with a placeholder like `f"placeholder+{user.pk}@invalid.local"`. Rationale: `createsuperuser` accepts empty input for the email prompt, so any developer (or CI bootstrap, or teammate clone) that previously ran `createsuperuser` more than once with the email left blank has two rows with `email=""` and the unique constraint will fail on insert. Backfilling makes the migration deterministic across machines. Reverse function is a no-op (placeholder addresses are harmless if they persist).
- All test fixtures and any in-test `User.objects.create_user(...)` calls must explicitly pass a unique `email=` argument from this unit onward. The empty-string collision is a foot-gun: two `create_user(...)` calls without `email=` within the same test will fail at the second insert.

**Patterns to follow:**
- Existing `items/migrations/0001_initial.py` style for the migration file.
- `RunPython` data-migration pattern from the Django docs (no precedent in this repo's migrations yet).

**Test scenarios:**
- Happy path — `User.objects.create_user(username="a", email="a@example.com", password="x")` then a second `create_user` with the same email raises `IntegrityError`.
- Smoke — `uv run python manage.py migrate items` runs cleanly from a fresh DB.
- Smoke — `uv run python manage.py migrate items` runs cleanly against a DB pre-seeded with two `email=""` rows (the RunPython step rewrites them to distinct placeholders before the unique constraint applies). The test can use `migrator` fixture from `pytest-django` or just pre-create the rows in a `TestCase` set-up and re-run migrations — pick whichever is simpler given there's no existing migration test in the repo.
- No assertions about the migration file's internals (brittle).

**Verification:**
- `uv run python manage.py migrate` applies cleanly on the current dev DB and on a DB freshly populated with `createsuperuser` defaults.
- The new IntegrityError test passes.

---

### U4. Signup flow (form, views, templates, URLs)

**Goal:** Public signup that creates `is_active=False` users with `username=email`, then redirects to a "pending approval" page. Approved users can subsequently log in via U1's template.

**Requirements:** R1, R2, R3, R4, R5, R6, R14, R16, R17

**Dependencies:** U1 (login template — signup page links to it), U3 (email uniqueness migration)

**Files:**
- Create: `app/templates/registration/signup.html`
- Create: `app/templates/registration/signup_pending.html`
- Modify: `app/items/forms.py` (add `SignupForm`)
- Modify: `app/items/views.py` (add `signup`, `signup_pending` FBVs)
- Modify: `app/items/urls.py` (add `signup/` and `signup/pending/` routes)
- Test: `app/tests/test_auth_signup.py`

**Approach:**
- `SignupForm(UserCreationForm)`:
  - `Meta.model = User`, `Meta.fields = ("email", "first_name", "last_name")` (password fields come from `UserCreationForm` itself).
  - Mark `email`, `first_name`, `last_name` as required in the form (the model has them as blank-allowed by default).
  - Apply `INPUT_CLASSES` to all field widgets, mirroring `items/forms.py` style.
  - Override `clean_email(self)` to normalize input: strip whitespace, then lowercase. Return the normalized value. Reason: `EmailField` does not lowercase, `BaseUserManager.normalize_email` only lowercases the domain, and SQLite/Postgres `VARCHAR` uniqueness is case-sensitive — without normalization, `Anna@Example.com` and `anna@example.com` would both pass the U3 unique constraint, defeating R3 for a determined user and polluting the approval queue with duplicates. Using `clean_email` (rather than only normalizing inside `save()`) means the form's own duplicate-detection error fires on case-different submissions.
  - Override `save(self, commit=True)`:
    1. `user = super().save(commit=False)` — runs `UserCreationForm`'s password hashing.
    2. `user.username = user.email[:150]` (the email value here is already the normalized one from `clean_email`).
    3. `user.is_active = False`.
    4. `if commit: user.save()`.
- `signup` view (FBV): GET renders the form; POST validates and saves, then `redirect("signup_pending")`. Anonymous-accessible (no `@login_required`). **Redirect authenticated users to `LOGIN_REDIRECT_URL` at the top of the view** — an already-logged-in admin or member who hits `/signup/` should not be able to create a ghost `is_active=False` user that pollutes the approval queue.
- `signup_pending` view (FBV): renders a simple template explaining the wait. Anonymous-accessible. Pure content page, no form. **Redirect authenticated users to `LOGIN_REDIRECT_URL`** with the same guard as `signup` — once approved, the bookmarked URL should send them onward, not show stale "Konto wird geprüft" copy.
- URL names: `signup`, `signup_pending`. Paths: `signup/`, `signup/pending/`.
- Templates extend `base.html`, use the standard form idiom from `item_create.html`. German copy: heading "Registrieren", submit "Konto anlegen". `signup_pending.html` heading "Konto wird geprüft" with a paragraph explaining the admin-approval wait **plus a prominent link to `/login/`** ("Bereits freigeschaltet? Zur Anmeldung") so an approved member returning to the bookmarked URL has a single click to the next step.

**Patterns to follow:**
- `app/items/forms.py` `INPUT_CLASSES` constant.
- `app/items/templates/items/item_create.html` form layout.
- `app/items/views.py` FBV structure (`request.method == "POST"` branching, `form.save()`, `redirect(...)`).

**Test scenarios:**
- Happy path — `client.post("/signup/", {"email": "a@example.com", "first_name": "Anna", "last_name": "S", "password1": "complex-pw-1234", "password2": "complex-pw-1234"})` creates a `User` with `is_active=False`, `username == "a@example.com"`, hashed password, and redirects to `/signup/pending/`. **Covers F1** (signup leg) and the AE2 precondition (creating an inactive user).
- Edge — `GET /signup/` returns 200; body contains "Registrieren".
- Edge — `GET /signup/pending/` returns 200 for anonymous users; body contains "Konto wird geprüft" and a link to `/login/`.
- Behavior — authenticated `client.force_login(user)` then `client.get("/signup/")` redirects to `LOGIN_REDIRECT_URL` (`/`); `client.post("/signup/", {...})` does the same and does **not** create a new `User` row (assert `User.objects.count()` is unchanged across the request).
- Behavior — authenticated `client.get("/signup/pending/")` redirects to `LOGIN_REDIRECT_URL`.
- Error — duplicate email: pre-create a `User` with `email="anna@example.com"`, then post the signup form with the same email. Response is 200 with a form error on the `email` field. **Covers AE1** (signup half).
- Error — case-different duplicate email: pre-create `email="anna@example.com"`, post signup with `email="Anna@Example.com"`. Response is 200 with the same form error (proves `clean_email` normalization).
- Error — whitespace-padded duplicate email: pre-create `email="anna@example.com"`, post signup with `email="  anna@example.com  "`. Response is 200 with the same form error.
- Error — `password1 != password2`: 200, form re-rendered with the password-mismatch error.
- Error — too-short password: 200, form re-rendered with a `MinimumLengthValidator` error (proves R6 — stock validators are applied via `UserCreationForm`).
- Error — missing required field (e.g., omit `first_name`): 200, form re-rendered with a required-field error.
- Integration — created user (with the form's password hash) cannot log in via the login form until `is_active=True` is set; flipping `is_active=True` directly on the DB row allows the same credentials to log in. **Covers AE2** (signup-side half) — the full end-to-end with admin approval lives in U5.
- Behavior — login page link to signup (from U1) actually points at `/signup/`.

**Verification:**
- Manual: navigate to `/signup/`, submit valid form, land on pending page, attempt login → blocked, flip `is_active` via Django admin, retry login → succeeds.
- All signup tests pass.

---

### U5. Custom `UserAdmin` for the approval workflow

**Goal:** Replace the stock `admin.site.register(User, UserAdmin)` with a subclass that surfaces pending signups in Django admin's user list — `is_active` filter, useful `list_display`.

**Requirements:** R11, R12, R13

**Dependencies:** U4 (no functional dep; sequenced last so the admin UX lands once there's something to approve)

**Files:**
- Modify: `app/items/admin.py`
- Test: `app/tests/test_user_admin.py`

**Approach:**
- Define `class CustomUserAdmin(UserAdmin):` with:
  - `list_display = ("email", "first_name", "last_name", "is_active", "is_staff", "date_joined")`
  - `list_filter = UserAdmin.list_filter` (already includes `is_active`, `is_staff`, `is_superuser`, `groups`); explicitly set it to make intent visible.
  - `ordering = ("-date_joined",)` so newest signups bubble to the top.
- Unregister the stock registration and register `User` with `CustomUserAdmin`. Or use `@admin.register(User)` decorator on the subclass — match whichever style the rest of `items/admin.py` uses.
- Do **not** add bulk-approval actions (origin scope boundary).
- **Documented admin convention** (not enforced by code): when creating users via Django admin's add-user form, set the username to the user's email address. This keeps the email-as-credential contract (R7) intact for admin-created accounts. Stock `CustomUserAdmin` does not auto-sync; admin discipline is the only mitigation. The scenario is rare (mostly first-deploy colleague-admin bootstrap) and the cost of forgetting is trivial (the user types their username instead of their email and it works). Capture this convention as a short comment in `items/admin.py` next to the `CustomUserAdmin` definition.

**Patterns to follow:**
- Existing `app/items/admin.py` registration style.

**Test scenarios:**
- Behavior — superuser GET on `/admin/items/user/` returns 200 and the response contains the email of a pre-created pending user.
- Behavior — superuser GET on `/admin/items/user/?is_active__exact=0` returns 200 and the response contains the pending user's email; the response does not contain an approved user's email created in the same test. (Validates the `is_active` filter works as wired.)
- Integration (end-to-end AE3) — single test that walks the full origin path: (1) anonymous `client.post("/signup/", {...})` creates a pending user via U4's form; (2) superuser `client.post` on the admin change form sets `is_active=True`; (3) anonymous `client.post("/login/", {...})` with the same credentials succeeds and redirects to `LOGIN_REDIRECT_URL`. **Covers AE3** (full path: signup → admin approves → login works). This is the only test in the plan that exercises U1, U4, and U5 together; per-unit tests verify the slices in isolation.
- Smoke — `CustomUserAdmin.list_display` contains `"email"`, `"first_name"`, `"last_name"`, `"date_joined"`, `"is_active"`.

**Verification:**
- A superuser can land on `/admin/items/user/`, filter by `is_active=No`, see new signups, click into one, flip the flag, save, and the user can then log in.

---

## System-Wide Impact

- **Interaction graph:** `base.html` change affects every page rendered by the project. The conditional logout chrome must not break existing `items/` templates that already render under `@login_required`.
- **Error propagation:** Signup form errors surface inline via the existing red-error-block template idiom. Login errors use Django's stock `AuthenticationForm` error messaging — single generic message for all failure modes (deliberate, per R8).
- **State lifecycle risks:** Email-uniqueness migration on a deployed DB with duplicate emails would fail. The app has not yet deployed; local dev DBs may have test users created without unique emails. Verification step in U3 covers the cleanup.
- **API surface parity:** No HTTP API surface here. The Django admin URL surface (`/admin/items/user/`) gains a custom filter list and ordering; no field is removed.
- **Integration coverage:** AE2 (signup-but-can't-log-in) is split: U4 verifies the signup-side half (user created with `is_active=False`, login attempt against the form fails generically); U1 verifies the login-side half (an inactive user with the correct password gets the same generic error as wrong-password / unknown-email). AE3 (signup → admin approves → log in) is exercised end-to-end in **one** integration test in U5 that runs the full path through `client.post` to `/signup/`, the admin change form, and `/login/`. U4 does not own an end-to-end test that spans U1's template.
- **Unchanged invariants:**
  - `AUTH_USER_MODEL` stays at `items.User`; no swap to a custom `AbstractBaseUser`.
  - `AUTH_PASSWORD_VALIDATORS` unchanged (R6).
  - `LOGIN_URL`, `LOGIN_REDIRECT_URL` unchanged.
  - Existing `@login_required` on the v1 item views keeps working — those views already redirect to `LOGIN_URL` on anonymous requests.
  - Django admin behavior for superusers (`createsuperuser`) is preserved by inheriting from stock `UserAdmin`.

---

## Risks & Dependencies

| Risk | Mitigation |
|------|------------|
| Email-uniqueness migration fails on a DB with pre-existing duplicate or blank emails | U3 prepends a `RunPython` data step that rewrites every `email=""` row to a per-pk placeholder before the unique constraint applies. Covers `createsuperuser`-with-blank-email DBs that any teammate may have locally. |
| Auth surface ships before settings are hardened — `DEBUG=True`, `SECRET_KEY = "django-insecure-…"`, empty `ALLOWED_HOSTS`, no `SESSION_COOKIE_SECURE` / `CSRF_COOKIE_SECURE` / `SECURE_HSTS_*`, no `SECURE_PROXY_SSL_HEADER` | A separate deploy-hardening plan must land before first public deploy. This auth plan delivers behavior on the assumption those settings will be configured externally; finishing U1–U5 does **not** make `inventory/settings.py` production-safe. Track as a hard prerequisite, not a v2 nice-to-have. |
| `username` truncation collisions for very long emails sharing a 150-char prefix | Real-world emails are far under 150 chars; uniqueness is enforced on `username` (inherited) and on `email` (U3) — a collision would fail at insert time with a clean IntegrityError surfaced as a form error. Accepted risk. |
| Custom `UserAdmin` accidentally breaks superuser creation or password change | Subclass inherits from Django's `UserAdmin`; tests in U5 exercise the admin list view but not the change form — manual verification step covers password-change path. |
| Anonymous user lands on a `@login_required` view, hits `/login/`, but the signup link is invisible | U1 explicitly tests for the signup link in the rendered login page. |
| Django version drift (currently `>=6.0`) changes `LogoutView` behavior again | Pinned by `uv.lock`; the U2 GET-returns-405 test catches breakage if floors are bumped. |

---

## Sources & References

- **Origin document:** `docs/brainstorms/auth-v1-requirements.md`
- Related code: `app/inventory/urls.py`, `app/inventory/settings.py`, `app/items/models.py`, `app/items/admin.py`, `app/items/forms.py`, `app/items/views.py`, `app/templates/base.html`, `app/items/templates/items/item_create.html`
- Related learnings: `docs/solutions/design-patterns/django-inline-formset-collision-errors-2026-05-18.md` (adjacent only, not load-bearing)
- Related plan (preceding track): `docs/plans/2026-05-18-001-feat-item-identity-v1-plan.md`
