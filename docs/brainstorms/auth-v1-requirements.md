---
date: 2026-05-18
topic: auth-v1
---

# Authentication v1

## Summary

Ship the smallest auth surface that lets the app deploy: self-service registration, admin-approved access, and login/logout — using `django.contrib.auth` as-is, with no email sending of any kind. Email features (notifications, password reset, verification) land in a v2 once email infrastructure is in place.

---

## Problem Frame

The Fechten-Inventar app is approaching its first deploy. Login is wired in URL config (`inventory/urls.py`), `LOGIN_URL = "/login/"`, and the v1 views added under the item-identity track use `@login_required` — but `templates/registration/login.html` does not exist, so any login attempt 500s. No signup view, no logout template, no approval flow.

The user population is a single fencing club at Hochschulsport Universität Göttingen — likely 20–40 members who know each other in person. STRATEGY.md commits to a flat structure with no admin tier for inventory work (anyone can stocktake, lend, etc.), but the app still needs a notion of "approved member" so the deployed instance isn't open to the public, and so lending and stocktake actions attribute to a real person.

Carrying cost matters more than feature count: this is a hobbyist-scale club app, not SaaS. Heavier auth stacks (allauth, full email-verification flows, password reset, account-edit pages) bring real maintenance and styling overhead. The pain here is "deploy is blocked," not "users are clamoring for self-serve password reset."

---

## Actors

- A1. **Prospective member**: visitor who wants to use the app; submits the signup form, waits for approval.
- A2. **Approved member**: club member with `is_active=True`; logs in and uses the app.
- A3. **App admin**: trusted club member with `is_staff=True`; reviews pending signups in Django admin and flips `is_active`. No relation to inventory permissions (those remain flat).

---

## Key Flows

- F1. **Sign up and wait for approval**
  - **Trigger:** A1 visits the signup page.
  - **Actors:** A1, A3.
  - **Steps:** A1 submits email, first name, last name, and password. The app creates a `User` with `is_active=False`. A1 lands on a "pending approval" page telling them an admin will activate their account and they can return to log in later. A3 sees the new user in Django admin (no in-app notification; no email) and flips `is_active=True` after verifying the person through whatever channel the club already uses.
  - **Outcome:** A1 becomes A2 once approved; can then log in.
  - **Covered by:** R1, R2, R3, R4, R5, R6.

- F2. **Log in**
  - **Trigger:** A2 visits the login page.
  - **Actors:** A2.
  - **Steps:** A2 submits email + password. Django authenticates against the inactive-checking backend; on success, A2 is redirected to `LOGIN_REDIRECT_URL`.
  - **Outcome:** A2 is authenticated.
  - **Failure path:** Wrong credentials, unknown email, or account not yet approved all yield the same generic "incorrect email or password" message — no leakage of which case applies.
  - **Covered by:** R7, R8, R9.

- F3. **Log out**
  - **Trigger:** A2 clicks logout in the app chrome.
  - **Actors:** A2.
  - **Steps:** Submits a POST to the logout endpoint; session is cleared; lands on the login page (or a logged-out landing).
  - **Outcome:** A2 is anonymous.
  - **Covered by:** R10.

---

## Requirements

**Signup**
- R1. The app exposes a public signup page reachable from the login page.
- R2. Signup collects email, first name, last name, password, and password confirmation. All five are required.
- R3. Email must be unique across users; submitting an already-used email returns a form error without revealing whether that email is approved, pending, or never seen.
- R4. New users are created with `is_active=False` and cannot log in until an admin flips the flag.
- R5. After successful signup, the user lands on a "pending approval" page that explains an admin will activate their account and that they can return later.
- R6. Password validation uses Django's existing `AUTH_PASSWORD_VALIDATORS` settings unchanged.

**Login and logout**
- R7. The login form accepts email as the credential, not a separate username.
- R8. Failed logins — wrong password, unknown email, or unapproved account — all return the same generic error. The form must not distinguish these cases in its response.
- R9. Successful login redirects to `LOGIN_REDIRECT_URL`.
- R10. Logout is a POST-only action available from the app's logged-in chrome and ends the session.

**Admin approval**
- R11. App admins (`is_staff=True`) approve pending signups by toggling `is_active` in Django admin.
- R12. Django admin's user list must make it easy to spot pending signups (e.g., filter by `is_active=False`) and to see the email, first name, last name, and signup date.
- R13. No new permission model, group, or role is introduced; `is_staff` is the app-admin signal.

**Identity and attribution**
- R14. `User.username` is auto-populated from email so existing `AbstractUser`-based code keeps working without a custom user model migration.
- R15. Lending and stocktake records (existing and future) attribute actions to the authenticated `User`; display names use first name + last name where the UI needs a human-readable label.

**Pages and styling**
- R16. Login, signup, and pending-approval pages are styled with the project's Tailwind setup and extend `base.html`.
- R17. No HTMX is required for any auth page; standard form submits are acceptable.

---

## Acceptance Examples

- AE1. **Covers R3, R8.** Given an existing user `anna@example.com` (approved), when a new visitor submits the signup form with `anna@example.com`, the form returns "this email is already registered" — wording that does not reveal account state. When a visitor instead attempts to log in as `anna@example.com` with the wrong password, the login form returns the generic "incorrect email or password" — identical to the response for an unknown email or an unapproved account.

- AE2. **Covers R4, R7, R8.** Given a user just submitted the signup form successfully (`is_active=False`), when they immediately attempt to log in with their correct password, the login form returns the same generic "incorrect email or password" error — not "your account is pending approval."

- AE3. **Covers R4, R5, R11.** Given a prospective member completes signup, when they land on the pending-approval page they see copy explaining an admin will activate their account; when the admin flips `is_active=True` in Django admin and the member returns later, they log in successfully with no further intervention.

---

## Success Criteria

- The app can be deployed to a public URL and only approved club members can reach the gated views; an unauthenticated visitor lands on the login page.
- An admin can take a new member from "wants access" to "logged in" using only Django admin and an out-of-band conversation — no shell access, no code changes.
- A planning agent (`ce-plan`) reading this doc can produce a unit plan without inventing scope: every page, form, model change, and permission decision is named or explicitly deferred.
- A reviewer can verify that auth v1 introduces no new dependencies beyond what's already in `pyproject.toml`.

---

## Scope Boundaries

- Any kind of email sending: signup notifications to admin, approval notices to user, password-reset emails, email-verification emails. SMTP/console-backend choice is deferred until v2.
- Self-serve password reset and self-serve password change. Forgotten passwords are handled out-of-band by an admin via Django admin.
- Self-serve account-edit page (change email, name, password). Admins edit via Django admin if needed.
- 2FA, social login, university SSO (Hochschulsport / Shibboleth / etc.).
- Rate limiting, captcha, brute-force lockout on the login or signup forms.
- Soft-delete or archive of users; deactivation UX beyond manually clearing `is_active`.
- Audit log of approval or login events.
- Bulk-approval UI or a dedicated signup-queue page inside the app. Admins use Django admin.
- A custom `AbstractBaseUser` model. `AbstractUser` with auto-populated username stays.

---

## Key Decisions

- **Stock `django.contrib.auth`, not `django-allauth`.** Allauth's templates universe, settings sprawl, and learning curve are real carrying cost for a flat 20–40-person club. If we later need 2FA, social login, or hit 100+ users where self-serve password reset becomes load-bearing, migration to allauth is a known path.
- **Email is the login credential; username is auto-derived.** Club members don't think in usernames; email is the natural identifier. Keeping `AbstractUser` with `username=email` avoids a custom user model migration on top of the squashed `0001_initial.py`.
- **`is_staff` is the app-admin signal.** Avoids inventing a permission model when Django already ships one that fits.
- **Admin approval substitutes for email verification.** The admin contacts the prospective member out-of-band (in person, club chat) before flipping `is_active`. The app stores no "email verified" state.
- **Failed-login and signup responses do not leak account state.** Pre-approval login attempts return the same generic error as wrong-password and unknown-email cases. Mitigates user enumeration on a public-facing deploy.
- **No rate limiting in v1.** Small private club, low attack surface, admin gate catches abuse. Revisit if abuse appears.

---

## Dependencies / Assumptions

- The squashed `items/migrations/0001_initial.py` already defines `User(AbstractUser)` with no extra fields. v1 does not add fields; it adds behavior (auto-set `username=email`) via the signup form / model save path, not via migration.
- `LOGIN_URL = "/login/"` and `LOGIN_REDIRECT_URL = "/"` in `inventory/settings.py` are correct as-is.
- `django.contrib.auth` is already in `INSTALLED_APPS`; `AuthenticationMiddleware` is wired.
- Deploy target supports HTTPS at the app level. Auth is shipped over HTTPS; cookie security settings are a deploy concern, not a v1 requirement here.
- Initial app admin is created via `createsuperuser` at deploy time. Promoting subsequent admins happens by toggling `is_staff` in Django admin.

---

## Outstanding Questions

### Deferred to Planning

- [Affects R2, R7][Technical] Should email uniqueness be enforced at the model level (a `unique=True` on `User.email`, requiring a migration) or only at the form level? The squashed `0001_initial.py` currently inherits Django's default (email not unique). Planning to decide based on the cost of the additional migration vs. the cost of catching duplicates only at form-validation time.
- [Affects R10][Technical] Where logout lives in the app chrome — `base.html` header, a user menu, a separate account page — is a UI choice to be made during planning alongside whatever navigation exists at deploy time.
- [Affects R14][Technical] Exact mechanism for keeping `username` in sync with `email` (custom `ModelForm.save`, signal, model `save()` override) is a planning-time decision.
