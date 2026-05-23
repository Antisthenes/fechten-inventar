---
title: "feat: Design System v1 (mobile-first gym ergonomics)"
type: feat
status: paused-after-phase-1
date: 2026-05-23
origin: docs/design/2026-05-19-claude-design-bundle/
---

# feat: Design System v1 (mobile-first gym ergonomics)

> **Status (2026-05-23):** Phase 1 shipped on branch `feat/design-tokens` — U1–U9 landed (tokens, Material/Gegenstand wording, mobile shell with top app bar + bottom tab bar + sticky-action slot, restyled auth / lookup / create / detail screens, condition-badge template tag). T4 (custom category SVGs), T5 (`LoanSession` model + Verleih screens), and T6 (four-eyes Rückgabe) are **deferred** and will resume here when picked up again — no split plan, the pause point was already anticipated in Phased Delivery.

## Summary

Land the Claude-Design handoff bundle in six tracks, each broken into small, independently-shippable units suitable for the project's step-by-step cadence. Tracks 1–3 (tokens, mobile shell, restyled existing screens) are the immediate scope and ship first. Tracks 4–6 (custom category SVGs, session-based Verleih, four-eyes Rückgabe) are planned here for sequencing clarity but each lands behind explicit user go-aheads. The visual source-of-truth lives at `docs/design/2026-05-19-claude-design-bundle/`.

---

## Problem Frame

The app currently runs the Django-default look-and-feel: Tailwind blue-600 primary, 1px gray borders, system fonts, no condition pills, no lending UI. The product owner has confirmed two binding constraints that the current chrome does not satisfy:

1. **99 % of Verleih / Rückgabe / Inventur happens on a phone at the gear cabinet.** The current desktop-style nav, the small input fields, and the lack of a bottom-tab-bar make the app awkward on phones held one-handed with gear in the other.
2. **The Tailwind/Bootstrap blue is generic.** The brand needs an identifier that reads as "fencing tool", not "first React tutorial". The design bundle proposes **Fechtgrün** (`#0E5260`, deep petrol teal), with 2px borders carrying the elevation work, hero buttons up to 72px tall, and condition pills (green → green → amber → red) as a first-class pattern.

The full visual + interaction spec, all user decisions, and the JSX click-thru prototype are preserved at `docs/design/2026-05-19-claude-design-bundle/` and treated as the origin document for this plan.

---

## Requirements

R-IDs are derived during planning since the origin is a design bundle, not a structured requirements doc. They consolidate the user's explicit decisions from `docs/design/2026-05-19-claude-design-bundle/chats/chat1.md` and the visual rules in `docs/design/2026-05-19-claude-design-bundle/project/README.md`.

- **R1.** The brand primary across the UI is **Fechtgrün** (`--primary-600` = `#0E5260`, hover `--primary-700` = `#0a3f4b`, focus ring `--primary-500` = `#1b7280`). Tailwind blue ceases to be the primary action color anywhere in user-facing chrome.
- **R2.** Touch targets follow the tokenised floor: 44 px minimum (any interactive element), 56 px comfy (primary action default), 72 px hero (one-handed actions: scan, mark found). No interactive element below 44 px.
- **R3.** Inputs, secondary buttons, alias pills, session rows, tab-bar dividers, and any structurally-significant border are **2 px**, not 1 px. Hairlines (`gray-200`) stay 1 px and are reserved for non-interactive structural dividers.
- **R4.** Type scale is the gym-ergonomics scale (13/15/17/20/30/40 px) with body at 17 px and one-handed action buttons at `font-bold` (700). System font stack only — no webfont.
- **R5.** The primary domain noun in UI copy is **Material** (collective) with **Gegenstand** as the singular fallback. The English loanword "Item" never appears in user-facing strings. The Django `Item` model class name in code is unchanged.
- **R6.** The app shell is mobile-first: thin top bar (Brand + Avatar-as-logout) + persistent **bottom-tab-bar** with the active tabs (Suchen / Hinzufügen initially, Verleih added when T5 lands), plus a **sticky-action zone** that primary CTAs use on action-heavy screens. Safe-area insets are respected on iOS.
- **R7.** Item detail surfaces the canonical alias as a filled `gray-900` chip with white text. Condition is rendered as a coloured pill (Neu / Gut / Akzeptabel / Schlecht → `--condition-new/good/fair/poor` token families), not plain text.
- **R8.** Each `Category` has a custom inline SVG glyph (Florett / Degen / Säbel / Maske / Jacke / Hose / Handschuh / Plastron) at 1.75 px stroke, `currentColor`, 24×24 viewBox. No Lucide, no Heroicons, no emoji.
- **R9.** **Lending is session-based.** A user starts an *Ausleihe* with an Anlass (free-text field), then adds Materialien through narrowing-tile fuzzy code search. Several open Ausleihen per user are allowed, distinguished by Anlass.
- **R10.** **Returns follow the four-eyes principle.** A different signed-in club member must confirm each return. Both the borrower's and the confirming member's names are persisted on the returned-item record. Partial returns are allowed — the Ausleihe stays open with the missing Materialien.
- **R11.** Narrowing-tile fuzzy search: typing into the code input filters the alias set live. Above 6 candidates, only the count is shown; at ≤ 6, each candidate renders as a tappable tile with category icon + code. Tapping a tile adds the Material to the Ausleihe.
- **R12.** Überfällig-Schwelle defaults to 14 days from `opened_at` for an open session.

**Origin decisions (verbatim from the design chat):**
- Logo: wordmark `Fechten-Inventar` is canonical; no SVG mark adopted.
- "Recently viewed" list is rejected.
- Anlass: free-text field only (no quick-pick chips).
- Verlauf tab is filtered to the current user, not club-wide.
- No emoji decoration anywhere, including no 👁👁 in the four-eyes banner — banner uses a thick left border instead.

---

## Scope Boundaries

In scope (immediate, T1–T3):

- Design-token introduction, Material wording sweep, mobile shell, and a restyle of every existing screen against the new tokens.

In scope (planned, T4–T6 — each lands behind an explicit user go-ahead):

- Custom category SVG icon set.
- `LoanSession` + `LoanSessionItem` data model, migrations, and admin registration.
- Session-based Verleih flow: home (My / All open / Verlauf), New session, AddItemSearch with narrowing tiles, Session detail, Check-in with four-eyes confirmation.

Out of scope:

- Dark mode. The token system is intentionally single-mode.
- Item photography / member-uploaded imagery on the detail view.
- Logo work beyond the existing wordmark.
- Stocktake walkthrough UX (separate future track).
- Searchable borrower picker (borrower is whoever started the session via `request.user` — no picker needed).
- Notifications, reminders, or email when an Ausleihe goes overdue. The 14-day rule only changes the rendered state.

### Deferred to Follow-Up Work

- **Member-facing audit log of return events** (who confirmed which return, when). The data is persisted by T6 but no dedicated audit view ships. Future PR.
- **Bulk-return flow** (confirm all items in one tap). T6 ships per-item checkboxes only.

---

## Context & Research

### Relevant Code and Patterns

- `app/templates/base.html` — current shell to rebuild against the mobile-first architecture.
- `app/items/templates/items/item_detail.html` — current detail page; reference for alias-list pattern that gets promoted to filled chips.
- `app/items/templates/items/item_lookup.html`, `app/items/templates/items/item_create.html` — current form/lookup patterns.
- `app/templates/registration/{login,signup,signup_pending}.html` — auth screens to restyle.
- `app/items/models.py` — `Item.Condition` TextChoices (`new/good/fair/poor` → German labels) drives the condition-pill mapping; `Loan` model is the prior simplified per-item lending model that T5 replaces with `LoanSession` + `LoanSessionItem`.
- `app/items/forms.py` — `INPUT_CLASSES` is the canonical input style today; T1/T3 supersede it via the new token-backed classes.
- `app/theme/static_src/src/styles.css` — Tailwind v4 entry point. The new tokens are defined here via the `@theme` directive so they become first-class utility classes (`bg-primary-600`, `min-h-touch-comfy`, etc.).

### Institutional Learnings

- `docs/solutions/` — checked: relevant patterns are the AuthenticationForm `error_messages` override and the `INPUT_CLASSES` constant. The Material wording sweep should preserve those override hooks.
- Project memory: **assert on behaviour/content, never on Tailwind classes or visual styling.** Restyle units therefore use `Test expectation: none` unless they also change copy or structure. Snapshot tests are not introduced.
- Project memory: **step-by-step cadence — one small step at a time, run tests after each, frequent commits.** Each U-step below is sized to one commit. Do not chain.

### External References

- `docs/design/2026-05-19-claude-design-bundle/project/README.md` — full visual spec.
- `docs/design/2026-05-19-claude-design-bundle/project/colors_and_type.css` — token definitions, the canonical reference for U1.
- `docs/design/2026-05-19-claude-design-bundle/project/ui_kits/inventory_app/` — JSX click-thru prototype showing the intended end-state (including the mobile shell + sticky-action behaviour). Treat as visual reference only — do not port the JSX structurally.
- `docs/design/2026-05-19-claude-design-bundle/chats/chat1.md` — user decisions and rationale.

---

## Key Technical Decisions

- **Tokens are defined via Tailwind v4 `@theme` in `app/theme/static_src/src/styles.css`, not as raw CSS custom properties on `:root`.** This makes them first-class utilities (`bg-primary-600`, `border-strong`, `min-h-touch-hero`, …) and keeps the template authoring style consistent with the current utility-class approach. The reference file `colors_and_type.css` in the bundle uses raw `:root` vars; that's a design-tool artifact, not the implementation pattern.
- **Sticky-action zone is implemented with `position: fixed` + `:has(.fi-sticky-action) main` padding reservation**, not a JS measurement. This matches the bundle's CSS and avoids JS in a no-JS-build project.
- **Bottom-tab-bar lives in `base.html` and is hidden on `<sm` only by hiding nothing — it is the canvas.** Desktop sees the same bottom tab bar; the layout is mobile-first and desktop inherits. (Bundle README, Gym ergonomics §.)
- **`LoanSession` replaces `Loan` rather than augmenting it.** The current `Loan` model has no production data (the lending UI never shipped) and the v1 plan defers a `Loan` migration. T5 ships a fresh `LoanSession` + `LoanSessionItem` migration; the unused `Loan` model is removed in the same migration to avoid a parallel structure. *(Confirm with user before T5 lands — see Open Questions.)*
- **Narrowing-tile search uses HTMX `hx-post` with a debounced `keyup` trigger on the code input**, swapping the result region. Matches the project's HTMX-first frontend convention; no client-side JS bundle needed.
- **Four-eyes constraint is enforced server-side**: the check-in view rejects a POST when `request.user.pk == session.borrower.pk` with a form-level error. Client-side disablement is decoration only.
- **Condition pill is a Django template inclusion tag** (`{% condition_badge item.condition %}`) rather than ad-hoc per-template markup, so the green/amber/red palette stays consistent and gets one canonical place to live.
- **Category SVG icons are inline-rendered via a template inclusion tag** (`{% category_icon category %}`), not static files. Inline rendering inherits `currentColor` cleanly and avoids a static-collection asset for eight tiny glyphs.

---

## Open Questions

### Resolved During Planning

- **Which Tailwind config strategy?** Tailwind v4 `@theme` in `app/theme/static_src/src/styles.css`. No JS config file is reintroduced.
- **Where does "Item" still appear?** Only in title/headings (`Item #{{ item.pk }}` fallback in `item_detail.html`, default `<title>`) and the Django `Item` model class. Codepaths/migrations/URL names stay; UI copy switches to "Material"/"Gegenstand".
- **Do hairlines also become 2 px?** No. Only interactive-or-structurally-significant borders. Hairlines (`gray-200`) stay 1 px.

### Deferred to Implementation

- **Exact debounce window for the narrowing-tile search (300 ms? 200 ms?)** — pick during U14 based on feel on a phone.
- **Whether `LoanSessionItem.returned_by` is nullable until confirmed, or whether un-returned items have no row** — pick the simpler shape when writing the migration in U17.
- **Whether the Verlauf tab paginates** — defer until there's enough closed sessions to matter; in the meantime, render all.

---

## Implementation Units

The units are grouped by track (T1–T6) for readability. The grouping is informational; the U-IDs are the canonical references. Track sequencing is strict: T1 → T2 → T3 → T4 → T5 → T6. Within a track, units land in the order listed.

---

### T1 — Design tokens + Material wording

### U1. Define design tokens via Tailwind `@theme`

**Goal:** Introduce the Fechtgrün primary ramp, condition colour families, focus-ring, touch-target spacing tokens, and font/radius/shadow tokens as first-class Tailwind v4 theme entries. Tokens are unused after this unit (templates still use blue-*); U2 wires them in.

**Requirements:** R1, R2, R3, R4

**Dependencies:** None

**Files:**
- Modify: `app/theme/static_src/src/styles.css`

**Approach:**
- Add a `@theme` block to `styles.css` defining: `--color-primary-{50,100,200,300,500,600,700,800}`, `--color-condition-{new,good,fair,poor}` (+ `*-bg` variants), `--color-loan-{active,overdue,returned}`, `--spacing-touch-{min,comfy,hero}` (44/56/72 px), `--radius-md` (6 px). Mirror the values in `docs/design/2026-05-19-claude-design-bundle/project/colors_and_type.css`.
- Keep `--color-blue-*` available (Tailwind defaults already include them); R1 is enforced in U2 by consumption, not by deletion of the ramp.
- Re-run Tailwind to confirm utilities resolve (`uv run python manage.py tailwind build`).

**Patterns to follow:**
- Tailwind v4 docs on `@theme` (the project is already on `@import "tailwindcss"` so `@theme` is supported).

**Test scenarios:**
- Test expectation: none — pure additive token introduction with no behaviour or copy change.

**Verification:**
- `uv run python manage.py tailwind build` succeeds.
- A throwaway `<div class="bg-primary-600 min-h-touch-hero">` in a template (later reverted) renders with Fechtgrün background and 72 px min-height in a quick browser sanity check.

---

### U2. Replace blue-* with primary-* in existing templates (Fechtgrün rollout)

**Goal:** Switch every user-facing utility class that uses Tailwind blue-* to the new `primary-*` ramp so the brand colour propagates without other structural changes.

**Requirements:** R1

**Dependencies:** U1

**Files:**
- Modify: `app/templates/base.html`
- Modify: `app/templates/registration/login.html`
- Modify: `app/templates/registration/signup.html`
- Modify: `app/templates/registration/signup_pending.html`
- Modify: `app/items/templates/items/item_lookup.html`
- Modify: `app/items/templates/items/item_create.html`
- Modify: `app/items/templates/items/item_detail.html`
- Modify: `app/items/forms.py` (the `INPUT_CLASSES` constant if it references blue)

**Approach:**
- Mechanical sweep of `bg-blue-600` → `bg-primary-600`, `hover:bg-blue-700` → `hover:bg-primary-700`, `text-blue-700` → `text-primary-700`, `ring-blue-500` → `ring-primary-500`, `focus:border-blue-500` → `focus:border-primary-500`, `border-blue-600` → `border-primary-600`.
- After the sweep, grep for remaining `blue-` matches in `app/**.html` and `app/**.py`; either justify each remaining occurrence (e.g., an info-only accent) or convert it.

**Patterns to follow:**
- Existing utility-class authoring style in `item_lookup.html`.

**Test scenarios:**
- Test expectation: none — pure colour swap, no behaviour/copy change. Per project memory, never assert on Tailwind classes.

**Verification:**
- `uv run pytest --no-cov` is green.
- `rg "blue-" app/` returns either zero hits or only justified occurrences.

---

### U3. Material / Gegenstand wording sweep

**Goal:** Replace user-facing "Item" with "Material" (collective) / "Gegenstand" (singular fallback) across templates and form copy. Django code (model class name, URL names, migration text, view names) stays.

**Requirements:** R5

**Dependencies:** None (could run in parallel with U2 in principle; here we sequence after U2 for a clean diff).

**Files:**
- Modify: `app/items/templates/items/item_detail.html` (title fallback `Item #{{ item.pk }}` → `Gegenstand #{{ item.pk }}`)
- Modify: `app/items/templates/items/item_lookup.html` (error/empty copy: "Kein Material mit diesem Code gefunden.")
- Modify: `app/items/templates/items/item_create.html` (heading and CTA: "Material hinzufügen" / "Hinzufügen")
- Modify: `app/templates/base.html` (page title block if it mentions Item; nav link "Hinzufügen" stays)
- Modify: `app/items/forms.py` (validation error strings referencing items by name use "Gegenstand")
- Test: `tests/items/test_views.py` (or wherever the affected views are covered) — assert the new copy in rendered responses.

**Approach:**
- Use the German copy table from `docs/design/2026-05-19-claude-design-bundle/project/README.md` §Content fundamentals as the canonical list. Cross-check that no "Item" remains in template rendered output via `rg "\\bItem\\b" app/**/*.html`.

**Patterns to follow:**
- Existing German copy style in `signup_pending.html` and `item_create.html`.

**Test scenarios:**
- Happy path: GET `item_create` view returns a page containing "Material hinzufügen" and "Hinzufügen" CTA text.
- Happy path: GET `item_lookup` with an unknown code shows "Kein Material mit diesem Code gefunden." (or the closest German phrasing actually used in the lookup template).
- Edge case: `item_detail` for an item with no canonical alias renders the fallback heading "Gegenstand #<pk>" (not "Item #<pk>").
- Happy path: form validation error for a colliding alias references the existing record as "Gegenstand" (or includes the new wording confirmed in the form).

**Verification:**
- `uv run pytest` is green and the new assertions pass.
- `rg "\\bItem\\b" app/**/*.html` returns no user-facing matches; remaining matches (if any) are clearly inside `{% block title %}` blocks that are overridden, or comments.

---

### T2 — Mobile shell (top app bar + bottom tab bar + sticky action + safe areas)

### U4. Mobile shell — top app bar + bottom tab bar in `base.html`

**Goal:** Rebuild `base.html` to the mobile-first shell: thin top bar with Brand left + Avatar-as-logout button right, persistent bottom-tab-bar with two tabs (Suchen, Hinzufügen — Verleih lands in T5), and the document head set up for `viewport-fit=cover` + dvh + safe-area insets.

**Requirements:** R6

**Dependencies:** U1 (touch-target tokens), U2 (Fechtgrün)

**Files:**
- Modify: `app/templates/base.html`

**Approach:**
- Update viewport meta to include `viewport-fit=cover`.
- Replace the desktop `<nav>` row with two stacked regions: `<header class="fi-appbar">` (Brand + Avatar button) and `<nav class="fi-tabbar">` (grid of 2 tab buttons today, 3 after T5).
- Use `min-height: 100dvh` on `<body>`; `padding-top: env(safe-area-inset-top)` on the app bar; `padding-bottom: env(safe-area-inset-bottom)` on the tab bar. Tab bar is `position: fixed; bottom: 0`.
- `<main>` gets a bottom padding equal to the tab-bar height (use a CSS variable so the sticky-action unit can extend it in U5).
- Avatar button is a `<form method="post" action="{% url 'logout' %}">` rendering the user's initials inside a 44 px circular button — keeps the logout-via-avatar interaction the bundle specifies.
- Active tab is derived from `request.resolver_match.url_name` in a small template tag (or inline `{% if %}` per tab — pick the simpler one).

**Patterns to follow:**
- The CSS shape from `docs/design/2026-05-19-claude-design-bundle/project/ui_kits/inventory_app/styles.css` (`.fi-appbar`, `.fi-tabbar`, `.fi-tabbar-button`, `.fi-tabbar-button.is-active`). Reauthor in utility classes where natural; promote to component classes in `styles.css` only when utility chains become unreadable.

**Test scenarios:**
- Happy path: an authenticated GET to `item_lookup` renders both `Suchen` and `Hinzufügen` nav links, plus a `<form action="/accounts/logout/" method="post">` containing a submit-able avatar button.
- Edge case: an anonymous GET to `login` does not render the bottom tab bar (no tab bar pre-login).
- Edge case: active-tab detection — on `item_lookup`, the Suchen tab has an `aria-current="page"` (or equivalent semantic marker) attribute; on `item_create`, the Hinzufügen tab does.

**Verification:**
- `uv run pytest` is green.
- Manual browser check at 375×667 (iPhone SE) and 1280×800 (desktop): bottom tab bar visible and 64 px+ tall in both; safe-area-bottom respected on iOS simulator if available; logout works by tapping the avatar.

---

### U5. Sticky-action zone primitive

**Goal:** Provide a `{% block sticky_action %}` slot in `base.html` that, when used, renders a fixed bar above the tab bar containing a hero primary CTA. The `<main>` content reserves enough bottom padding so nothing slips under it.

**Requirements:** R6

**Dependencies:** U4

**Files:**
- Modify: `app/templates/base.html`

**Approach:**
- Add an empty `{% block sticky_action %}{% endblock %}` immediately before the tab bar.
- Wrap the block in a container that is only rendered when the block has content (use `{% spaceless %}` or check via a context flag — pick the cleanest of the two).
- Use the CSS `:has(.fi-sticky-action) main { padding-bottom: var(--main-pad-with-sticky); }` pattern from the bundle. Define `--main-pad-with-sticky` so it accounts for tab bar + sticky action + safe-area.
- Document the contract in a one-line template comment: child templates put one `.fi-sticky-action` containing a single hero CTA into this block.

**Patterns to follow:**
- The `.fi-sticky-action` rule in `docs/design/2026-05-19-claude-design-bundle/project/ui_kits/inventory_app/styles.css`.

**Test scenarios:**
- Happy path: a template that overrides `{% block sticky_action %}` with a single button renders that button inside a `.fi-sticky-action` container at the bottom of the body, above the tab bar.
- Edge case: a template that does not override the block produces no sticky-action element in the rendered HTML (verify the container is conditionally rendered, not just empty).

**Verification:**
- `uv run pytest` is green.
- Spot-check in browser: a temporary CTA in `{% block sticky_action %}` of `item_create.html` (reverted after the check) sits above the tab bar and never overlaps the form.

---

### T3 — Restyle existing screens against tokens + shell

### U6. Restyle auth screens (login / signup / signup_pending)

**Goal:** Apply the gym-ergonomics treatment to the three auth screens: 56 px+ inputs, hero primary CTA, Fechtgrün focus ring, 2 px borders on inputs, German copy unchanged (already in `du` form).

**Requirements:** R2, R3, R4, R5

**Dependencies:** U4

**Files:**
- Modify: `app/templates/registration/login.html`
- Modify: `app/templates/registration/signup.html`
- Modify: `app/templates/registration/signup_pending.html`
- Modify: `app/items/forms.py` (`INPUT_CLASSES` becomes the 2-px-border, 56-px-min-height variant)

**Approach:**
- Replace the existing form button with a `min-h-touch-comfy` Fechtgrün primary, or `min-h-touch-hero` if the screen has only one CTA above the fold.
- Promote field labels to `font-medium text-sm tracking-wide` per the bundle.
- Error banners use `bg-red-50 border border-red-300 text-red-700 rounded` per the existing `error-surface` shape — bump border to 2 px if the surface contains interactive elements.
- Wrap inputs with the new INPUT_CLASSES.

**Patterns to follow:**
- `docs/design/2026-05-19-claude-design-bundle/project/preview/inputs.html` and `preview/buttons.html` for the visual targets.

**Test scenarios:**
- Test expectation: none — copy and behaviour unchanged; only chrome moves. Per project memory, restyle units do not assert on Tailwind classes.

**Verification:**
- `uv run pytest` is green (existing auth-v1 tests cover login/signup happy paths).
- Manual browser check: login on a 375 px viewport — input is full-width and ≥ 56 px tall, "Anmelden" button is hero-sized and fully tappable, focus ring is Fechtgrün.

---

### U7. Restyle `item_lookup` for one-handed code entry

**Goal:** Promote the code input to a large, centered field at the top of the page with a hero `Suchen` CTA, and surface the "not found" state with the `error-surface` treatment.

**Requirements:** R2, R3, R5

**Dependencies:** U4

**Files:**
- Modify: `app/items/templates/items/item_lookup.html`

**Approach:**
- Heading: `Material suchen` at `text-2xl font-semibold` (R4).
- Input: full-width, `min-h-touch-hero`, monospace (it's a code), `tracking-wide`, `text-2xl`. Autofocus on page load.
- CTA: hero primary, "Suchen", `min-h-touch-hero`.
- Not-found banner: `error-surface` with copy "Kein Material mit diesem Code gefunden."

**Patterns to follow:**
- The lookup screen in the JSX prototype (`docs/design/2026-05-19-claude-design-bundle/project/ui_kits/inventory_app/Screens.jsx`).

**Test scenarios:**
- Happy path: POST with a known canonical code redirects to `item_detail` (existing behaviour, unchanged — assertion is that it still does).
- Happy path: POST with an unknown code re-renders the page containing the literal string "Kein Material mit diesem Code gefunden.".
- Edge case: POST with the code in lowercase + leading whitespace still resolves to the same item (`Alias.save()` normalisation guarantees this; the test just confirms the lookup view feeds through it).

**Verification:**
- `uv run pytest` green; the not-found assertion replaces any old "Kein Item" assertion if one existed.

---

### U8. Restyle `item_create` for vertical-stack form

**Goal:** Single-column form with consistent 18 px field spacing and 24 px group spacing, large labels, hero "Hinzufügen" CTA pinned via `{% block sticky_action %}` so the button is reachable without scrolling on phones.

**Requirements:** R2, R3, R4, R5, R6

**Dependencies:** U4, U5, U6 (INPUT_CLASSES update lands there)

**Files:**
- Modify: `app/items/templates/items/item_create.html`

**Approach:**
- Strip any multi-column layout. Stack: Kategorie → Größe → Zustand → Hauptbezeichnung (canonical alias) → Weiterer Code (optional) → Notizen.
- Move the primary "Hinzufügen" button out of the form's natural flow and into `{% block sticky_action %}` — the form action remains the same; the submit button just lives in the sticky zone via `form="<form-id>"` attribute.
- Required-field marker: trailing ` *` on labels (R5 carryover from existing convention).
- Inline alias-collision error uses `error-surface` with the existing "{CODE} ist bereits ein Code für {item}" message (post-U3 wording).

**Patterns to follow:**
- Existing `item_create.html` field rendering; the bundle's `preview/form-pattern.html` for visual proportions.

**Test scenarios:**
- Happy path: POST with valid Kategorie + Hauptbezeichnung + Zustand creates the item and a canonical alias (existing behaviour).
- Happy path: the submit button still triggers form submission even though it lives outside the `<form>` tag (HTML5 `form="<id>"` attribute carries the wiring).
- Edge case: alias collision still renders the inline error with the new German wording from U3.

**Verification:**
- `uv run pytest` green.
- Manual browser check on 375 px: form is one column, sticky-action zone holds the "Hinzufügen" button, button is reachable without scrolling.

---

### U9. Restyle `item_detail` with canonical-pill, condition badge, and large heading

**Goal:** Promote the canonical alias to a filled `gray-900` chip with white text, render `Zustand` as a coloured pill via a new `{% condition_badge %}` template tag, lift the heading to 40 px, and arrange the metadata as a 2-column `dl` on `sm:` and above.

**Requirements:** R3, R4, R7

**Dependencies:** U4

**Files:**
- Create: `app/items/templatetags/__init__.py`
- Create: `app/items/templatetags/item_display.py` (defines `{% condition_badge condition %}` inclusion tag)
- Create: `app/items/templates/items/_condition_badge.html` (the badge fragment)
- Modify: `app/items/templates/items/item_detail.html`
- Test: `tests/items/test_template_tags.py`

**Approach:**
- `{% condition_badge condition %}` takes the raw `Item.Condition` value (`"new"`, `"good"`, `"fair"`, `"poor"`) and renders a `<span>` with the matching token classes (`bg-condition-new-bg text-condition-new`, etc.) plus the German label from `Item.Condition.choices`.
- Canonical alias chip: `bg-gray-900 text-white px-2 py-1 rounded font-semibold`. Non-canonical chips keep the 2 px `gray-300` outline.
- Heading: `text-3xl-to-4xl-on-sm` — i.e., 30 px on small viewports, 40 px above the dwarf breakpoint, per the bundle's type taper.

**Patterns to follow:**
- The `preview/condition-badges.html` card in the bundle for the badge colour mapping.

**Test scenarios:**
- Happy path: an `Item` with `condition="new"` renders the badge text `"Neu"` inside an element with token classes matching the new family (assert on text content, not on the Tailwind class — assert that the element contains the German label).
- Happy path: an `Item` with each of the four conditions renders the corresponding German label (`Neu`, `Gut`, `Akzeptabel`, `Schlecht`).
- Happy path: an item with a canonical alias renders the alias `code` inside the page (regression of existing behaviour).
- Edge case: an item with no canonical alias (defensive — shouldn't be possible under Item Identity v1 invariants, but guard anyway) renders the heading fallback "Gegenstand #<pk>" from U3.

**Verification:**
- `uv run pytest` green, the four condition labels test passes.
- Browser check: the four conditions render with the colour mapping documented in the bundle.

---

### T4 — Custom category SVG icon set

### U10. Custom category SVG inclusion tag

**Goal:** A `{% category_icon category %}` template tag renders one of eight inline SVGs for the canonical fencing categories (Florett, Degen, Säbel, Maske, Jacke, Hose, Handschuh, Plastron) at 24×24, 1.75 px stroke, `currentColor`. Falls back to a generic glyph for any unknown category name.

**Requirements:** R8

**Dependencies:** U9 (the templatetags package is created there)

**Files:**
- Modify: `app/items/templatetags/item_display.py` (add `category_icon` alongside `condition_badge`)
- Create: `app/items/templates/items/_category_icon.html` (renders the SVG block via a name → svg-snippet map; or a dispatch include — pick whichever reads cleaner)
- Modify: `app/items/templates/items/item_detail.html` (render the icon next to `Kategorie`)
- Test: `tests/items/test_template_tags.py` (covers `condition_badge` from U9; extend with `category_icon` cases)

**Approach:**
- Port the eight SVG bodies verbatim from `docs/design/2026-05-19-claude-design-bundle/project/ui_kits/inventory_app/CategoryIcon.jsx`, switching the JSX syntax to plain SVG.
- Match by `Category.name`. Unknown names render a generic outlined square (1.75 px stroke). Log a debug message on unknown names so the team notices new categories without an icon.
- All glyphs render with `stroke="currentColor"` so they inherit the text colour of the surrounding label.

**Patterns to follow:**
- The bundle's category-icons preview card (`docs/design/2026-05-19-claude-design-bundle/project/preview/category-icons.html`) for visual targets.

**Test scenarios:**
- Happy path: for each of the eight canonical category names (Florett, Degen, Säbel, Maske, Jacke, Hose, Handschuh, Plastron), the rendered fragment contains an `<svg>` element with `viewBox="0 0 24 24"`.
- Edge case: an unknown category name renders the fallback glyph (a single rect or generic outline).
- Edge case: passing `None` or an empty category name renders the fallback without crashing.

**Verification:**
- `uv run pytest` green.
- Browser check on `item_detail`: the icon is visible left of `Kategorie` value, sized to the surrounding line-height, and inherits the text colour.

---

### T5 — Verleih session model + screens (lands behind explicit user go-ahead)

### U11. `LoanSession` + `LoanSessionItem` model + migration

**Goal:** Introduce the session-based lending domain model. `LoanSession` has a `borrower`, `anlass` (free text), `opened_at`, optional `closed_at`. `LoanSessionItem` has `session`, `item`, `returned_at`, `returned_by` (the four-eyes confirmer). Remove the unused `Loan` model in the same migration.

**Requirements:** R9, R10, R12

**Dependencies:** None (clean of T1–T4)

**Files:**
- Modify: `app/items/models.py`
- Create: `app/items/migrations/0002_loansession.py`
- Test: `tests/items/test_loan_session.py`

**Approach:**
- `LoanSession`: `borrower = ForeignKey(User, on_delete=PROTECT, related_name="loan_sessions")`, `anlass = CharField(max_length=200)`, `opened_at = DateTimeField(default=timezone.now)`, `closed_at = DateTimeField(null=True, blank=True)`. `Meta.ordering = ["-opened_at"]`.
- `LoanSessionItem`: `session = ForeignKey(LoanSession, on_delete=CASCADE, related_name="items")`, `item = ForeignKey(Item, on_delete=PROTECT, related_name="loan_session_items")`, `returned_at = DateTimeField(null=True, blank=True)`, `returned_by = ForeignKey(User, on_delete=PROTECT, null=True, blank=True, related_name="returns_confirmed")`. Add a `is_overdue` property that compares `session.opened_at` to now against R12's 14-day default when `returned_at is None`.
- The migration removes `Loan` (model + table). Verify no test/admin code references it before writing the migration. If anything still references it, surface that as a blocker and bring it back to the user before proceeding.
- Add a `LoanSession.is_active` property (`closed_at IS NULL AND any item with returned_at IS NULL`) and a `mark_closed_if_complete()` helper that sets `closed_at` when every item is returned.

**Patterns to follow:**
- The existing `Loan` model in `app/items/models.py` for the field-ordering convention (`Meta.ordering`, `__str__`, `is_active`).

**Execution note:** Write the model tests **before** the migration. Confirm invariants in unit tests against the in-memory model first; the migration then just persists what the tests already prove.

**Test scenarios:**
- Happy path: creating a `LoanSession` with `borrower` + `anlass` produces an `opened_at` (auto-default) and `closed_at = None`.
- Happy path: adding two `LoanSessionItem`s to a session and marking only one returned keeps `session.is_active = True` and `closed_at = None`.
- Happy path: returning every item and calling `mark_closed_if_complete()` sets `closed_at`.
- Edge case: deleting an `Item` with active `LoanSessionItem` rows is blocked by PROTECT.
- Edge case: deleting a `LoanSession` cascades to its items.
- Edge case: `is_overdue` is True for an open `LoanSessionItem` on a session that opened more than 14 days ago and False on a session opened today.

**Verification:**
- `uv run pytest tests/items/test_loan_session.py` is green.
- `uv run python manage.py makemigrations --check` and `migrate` both clean.
- `python manage.py shell` round-trip: create a session, add items, mark returned, close — passes by hand.

---

### U12. Verleih home screen (My / All open / Verlauf)

**Goal:** The third tab "Verleih" routes to `verleih_home`, which renders three tabs: meine offenen Ausleihen, alle offenen Ausleihen (vereinsweit), eigener Verlauf (only my closed). A hero "+ Neue Ausleihe" sticks at the bottom.

**Requirements:** R6, R9

**Dependencies:** U5 (sticky action), U10 (category icons in session row), U11

**Files:**
- Modify: `app/items/views.py`
- Modify: `app/items/urls.py`
- Modify: `app/templates/base.html` (bottom tab bar gains the third tab)
- Create: `app/items/templates/items/verleih_home.html`
- Test: `tests/items/test_verleih_views.py`

**Approach:**
- Tab routing via query param (`?tab=mine|all|history`) to avoid duplicating the URL.
- Defaults to `mine`. Each tab is a different queryset on `LoanSession`.
- Session rows show: Anlass (bold), borrower name (muted), open count, overdue marker when applicable.

**Patterns to follow:**
- The existing `item_lookup` view + template for view shape.
- `docs/design/2026-05-19-claude-design-bundle/project/ui_kits/inventory_app/Screens.jsx` (`VerleihHomeScreen`) for the visual.

**Test scenarios:**
- Happy path: GET `verleih_home` with an authenticated user shows that user's open sessions under tab=mine.
- Happy path: tab=all shows open sessions from all users.
- Happy path: tab=history shows only the current user's closed sessions; another user's closed sessions do not appear.
- Edge case: unauthenticated GET redirects to login (via `@login_required`).
- Edge case: an empty result set renders an empty-state message ("Du hast keine offenen Ausleihen.").

**Verification:**
- `uv run pytest tests/items/test_verleih_views.py` green.

---

### U13. New-session screen (`anlass` only)

**Goal:** A form with a single free-text Anlass field. Submitting creates a `LoanSession` for `request.user` and redirects to the session detail (U15).

**Requirements:** R9

**Dependencies:** U12

**Files:**
- Modify: `app/items/views.py`
- Modify: `app/items/urls.py`
- Create: `app/items/templates/items/loan_session_new.html`
- Test: extend `tests/items/test_verleih_views.py`

**Approach:**
- `ModelForm` over `LoanSession` exposing only `anlass`.
- View sets `borrower=request.user` server-side.
- Hero "Ausleihe starten" CTA in `{% block sticky_action %}`.

**Patterns to follow:**
- `item_create` view + form pattern.

**Test scenarios:**
- Happy path: POST with `anlass="Training Mittwoch"` creates a `LoanSession` with `borrower=request.user` and redirects to `loan_session_detail` for the new session.
- Edge case: POST with an empty `anlass` re-renders the form with a "Pflichtfeld" / required-field error.
- Edge case: the `borrower` cannot be tampered with via a form field — even if the POST includes a `borrower` key, the view ignores it and uses `request.user`.

---

### U14. AddItem search with narrowing tiles (HTMX)

**Goal:** From a session detail page, the "+ Material hinzufügen" button opens an inline HTMX-driven search panel. As the user types into the code input, results swap in: above 6 matches, just the count; ≤ 6 matches, tappable tiles (category icon + alias code). Tapping a tile POSTs to add the item to the session and swaps the panel out.

**Requirements:** R9, R11

**Dependencies:** U10 (icons), U13, U15

**Files:**
- Modify: `app/items/views.py` (two new views: `loan_session_add_item_search` returning the partial, and `loan_session_add_item` performing the add)
- Modify: `app/items/urls.py`
- Create: `app/items/templates/items/_add_item_search.html` (the inline HTMX partial)

**Approach:**
- `hx-post` with `hx-trigger="keyup changed delay:300ms"` on the input. The view filters `Alias.objects.filter(code__icontains=value)` (since codes are uppercase-normalised, we can `.upper()` the input first and use `__contains`).
- Partial renders either `<p>{{ count }} Treffer</p>` or the tile grid.
- Adding an item: separate `hx-post` to the add endpoint with the alias's item id; on success, swap the entire search panel out and trigger a refresh of the item list area via `hx-swap-oob`.
- Server-side guard: cannot add the same `Item` twice to the same open `LoanSession`.

**Patterns to follow:**
- `docs/design/2026-05-19-claude-design-bundle/project/ui_kits/inventory_app/Screens.jsx` (`AddItemSearchScreen`) for the visual + interaction shape.
- The Django HTMX recipe of returning partial templates from views that detect `request.headers.get("HX-Request")`.

**Test scenarios:**
- Happy path: typing "9" when 30 aliases start with "9" renders the count "30 Treffer", no tiles.
- Happy path: typing "96" when 4 aliases start with "96" renders 4 tiles, each containing the alias code and a category icon.
- Happy path: clicking a tile POSTs to the add endpoint, creates a `LoanSessionItem`, and returns a partial that no longer shows the search panel.
- Edge case: adding an item already present in the session returns a 400 (or re-renders with an inline error) — the item is not double-added.
- Edge case: searching with whitespace + lowercase normalises to the canonical form before matching (e.g., "  96/3 " matches `96/3`).

**Verification:**
- `uv run pytest` green, both the partial and the add endpoint covered.
- Manual browser check: live narrowing feels responsive at 300 ms; tiles are ≥ 56 px tall.

---

### U15. Session detail screen

**Goal:** Show a `LoanSession`'s Anlass, borrower, opened_at, list of items (with per-item return status), and a context-aware sticky CTA. For an own open session: "+ Material hinzufügen" → opens U14's panel inline. For a foreign open session: "Rückgabe prüfen" → goes to U16's check-in screen.

**Requirements:** R6, R9, R10

**Dependencies:** U10, U11

**Files:**
- Modify: `app/items/views.py`
- Modify: `app/items/urls.py`
- Create: `app/items/templates/items/loan_session_detail.html`
- Test: extend `tests/items/test_verleih_views.py`

**Approach:**
- Per-item row: category icon + alias code + "Zurück" pill if `returned_at` is set + "Überfällig" marker if `is_overdue`.
- Sticky CTA decision happens in the view (sets a template context flag) — keep the template branching shallow.

**Test scenarios:**
- Happy path: a borrower viewing their own open session sees the "+ Material hinzufügen" CTA in the sticky zone.
- Happy path: a different user viewing the same open session sees the "Rückgabe prüfen" CTA in the sticky zone.
- Happy path: a closed session shows no sticky CTA (or a muted "Abgeschlossen am ..." footer).
- Edge case: a session with mixed returned/unreturned items renders each item's correct state pill.
- Edge case: unauthenticated GET redirects to login.

---

### T6 — Four-eyes Rückgabe

### U16. Check-in screen with four-eyes confirmation

**Goal:** A second user (not the borrower) opens the session, checks the per-item "zurück"-checkboxes, and confirms the return. Confirming records `returned_at = now()` and `returned_by = request.user` on each checked item, and closes the session if every item is now returned. Partial returns leave the session open.

**Requirements:** R10

**Dependencies:** U15

**Files:**
- Modify: `app/items/views.py`
- Modify: `app/items/urls.py`
- Create: `app/items/templates/items/loan_session_checkin.html`
- Test: extend `tests/items/test_verleih_views.py`

**Approach:**
- Per-item checkbox; the form submits a list of `LoanSessionItem.id`s to mark returned.
- View enforces R10 server-side: `if request.user.pk == session.borrower.pk: return HttpResponseForbidden` (or re-render with a form error). The template additionally renders the form disabled when the borrower is the current user, but the server check is the authoritative guard.
- Banner at top of the screen: thick left border (8 px Fechtgrün), bold "Vier-Augen-Prinzip" heading, body text explaining "Eine andere angemeldete Person bestätigt die Rückgabe."  *No emoji, no eye-pair glyph* (explicit user decision in the design chat).
- After save, recompute session state via `LoanSession.mark_closed_if_complete()`.

**Patterns to follow:**
- `docs/design/2026-05-19-claude-design-bundle/project/preview/four-eyes.html` for the banner visual.

**Test scenarios:**
- Happy path: User B confirms return of one of three items in User A's session. The item shows `returned_at`, `returned_by=User B`. The session stays open.
- Happy path: User B confirms return of the remaining two items. The session's `closed_at` is now set.
- Error path: User A (borrower) attempts to POST to the check-in endpoint for their own session. Returns 403 (or re-renders with an error). No `LoanSessionItem` is modified.
- Edge case: a returned item that is checked again is a no-op (idempotent).
- Edge case: a session with zero items renders the screen but the confirm button is disabled (no items to confirm).
- Integration: after a successful confirm that closes the session, GET `verleih_home?tab=history` for the borrower shows the session in their history.

**Verification:**
- `uv run pytest` green.
- Manual browser check across two browser profiles (User A + User B): the borrower sees the disabled state with an inline explanation; the confirmer can submit; both names appear on the resulting `LoanSessionItem` rows.

---

## System-Wide Impact

- **Interaction graph.** The bottom tab bar in `base.html` becomes a global navigation primitive; future screens are expected to live behind one of the three tabs or be modally pushed from one. The sticky-action zone is the recommended slot for any one-CTA screen going forward.
- **Error propagation.** The four-eyes rule is enforced server-side in U16 — any new entry point that mutates `LoanSessionItem.returned_*` fields must enforce the same guard. Add a class-level helper (`LoanSession.can_be_returned_by(user)`) in U11 so future entry points stay consistent.
- **State lifecycle risks.** `LoanSession.closed_at` is derived from per-item state. Any future code path that mutates `LoanSessionItem.returned_at` directly (admin actions, data fixes) must call `mark_closed_if_complete()` or risk a phantom-open session. Document this on the model.
- **API surface parity.** No external API surface; this is a server-rendered app. The HTMX endpoints in U14 are CSRF-protected by Django defaults.
- **Integration coverage.** U16's happy path is genuinely cross-layer (model + view + template + auth context for two users) — the integration test that drives a two-user return-and-close cycle is the load-bearing one.
- **Unchanged invariants.** `Item`, `Alias`, `Category` and the Item Identity v1 invariants (one canonical alias per item, uppercase-normalised codes, PROTECT on delete) are untouched. Auth (`AUTH_USER_MODEL`, signup approval flow, `@login_required` defense-in-depth) is untouched.

---

## Risks & Dependencies

| Risk | Mitigation |
|------|------------|
| Token names diverge between the bundle's `:root` vars and Tailwind v4 `@theme` (e.g., the bundle uses `--primary-600`, Tailwind utilities expect `--color-primary-600`). | U1 explicitly maps to `--color-*` names. Add a one-line comment in `styles.css` pointing to the bundle file so future maintainers see the canonical reference. |
| Sticky-action zone's `:has(.fi-sticky-action)` selector is unsupported in older browsers. | The product owner is on iOS Safari + Chrome on Android — both ship `:has()` (Safari 15.4+, Chrome 105+). For the small share of older clients, the worst case is content under the sticky bar, which is degraded but not broken. Document the requirement; do not add a JS fallback. |
| Removing the `Loan` model in U11 breaks something that still references it. | U11 starts with `rg "Loan\\b" app/ tests/` and halts before writing the migration if anything outside the deleted scope still references it. Open Questions section already flags this as a "confirm with user before T5 lands" item. |
| HTMX-keyup search hits the DB hard if a user types fast. | 300 ms debounce + a hard-limit on returned tiles to 6 + `Alias.code__icontains` is indexed by `Alias.code`'s uniqueness constraint. If performance turns out poor in U14, add `pg_trgm` later — out of scope. |
| Tailwind v4 `@theme` directive expects specific token name prefixes (`--color-*`, `--spacing-*`, `--radius-*`, `--font-*`). A wrong prefix silently drops the utility. | U1's verification step is "throwaway `<div>` renders with the new utility classes" — that catches drop-outs before they propagate. |
| The "Item" → "Material" sweep accidentally renames something inside a comment, migration, or test fixture that needs the old wording. | U3's verification grep scope is `app/**/*.html` and form/error strings only. Migrations and fixtures are explicitly excluded from the sweep. |

---

## Documentation / Operational Notes

- After T1–T3 land, update `CLAUDE.md`'s "UI conventions" subsection with: (a) the new `@theme` tokens as the source of truth, (b) the `{% condition_badge %}` and `{% category_icon %}` template tags, (c) the mobile shell + sticky-action contract.
- After T5–T6 land, update `CLAUDE.md`'s "State of the codebase" section to remove the "lending check-in/check-out UX … remains pending" note and replace with the session-based model.
- No data migration / production rollout concerns — this is a fresh app with no production deployment yet.

---

## Phased Delivery

### Phase 1 — Visual core (T1 + T2 + T3)
- U1–U9. Lands the design system end-to-end on the existing screens. Ship as a single PR per U-step, in order. After U9, the app looks like the bundle.

### Phase 2 — Category icons (T4)
- U10. Independently shippable; can land any time after U9. Optional from a strict-functionality standpoint but recommended before T5 because the icons are part of T5's narrowing-tile UX.

### Phase 3 — Session lending (T5)
- U11–U15. Lands the session model and four of the five Verleih screens. Each U-step is its own PR.

### Phase 4 — Four-eyes Rückgabe (T6)
- U16. The closing screen + the four-eyes guard. Ships last because it depends on all of T5.

Between phases, expect a user check-in before kicking off the next phase — the planned "explicit user go-ahead" for T4/T5/T6 is the pause point.

---

## Sources & References

- **Origin document (design bundle):** `docs/design/2026-05-19-claude-design-bundle/`
  - Visual spec: `docs/design/2026-05-19-claude-design-bundle/project/README.md`
  - Tokens reference: `docs/design/2026-05-19-claude-design-bundle/project/colors_and_type.css`
  - JSX click-thru prototype: `docs/design/2026-05-19-claude-design-bundle/project/ui_kits/inventory_app/`
  - User decisions chat: `docs/design/2026-05-19-claude-design-bundle/chats/chat1.md`
- Prior plans for context: `docs/plans/2026-05-18-001-feat-item-identity-v1-plan.md`, `docs/plans/2026-05-18-002-feat-auth-v1-plan.md`
- Project conventions: `CLAUDE.md`
