# Inventory app — UI kit

A hi-fidelity recreation of the Fechten-Inventar Django app as a click-through prototype.

## What's modelled

Each Django template in `app/templates/**.html` is mirrored by one screen component in `Screens.jsx`:

| Django template | Screen |
| --- | --- |
| `registration/login.html` | `LoginScreen` |
| `registration/signup.html` | `SignupScreen` |
| `registration/signup_pending.html` | `SignupPendingScreen` |
| `items/item_lookup.html` | `LookupScreen` (big monospace code input, hero "Suchen") |
| `items/item_detail.html` | `ItemDetailScreen` (+ inline condition mark grid, lend / return action) |
| `items/item_create.html` | `ItemCreateScreen` |
| `404.html` | `NotFoundScreen` |
| _— forward-looking_ | `VerleihHomeScreen`, `NewSessionScreen`, `AddItemSearchScreen`, `SessionScreen`, `CheckInScreen` (vier-Augen-Rückgabe) |

## Lending model

A forward-looking proposal that goes beyond the current Django source:

- **Ausleihe (LoanSession)** = `{ borrower, anlass, opened_at, items: [{ item_id, returned_at?, returned_by? }] }`
- A member can have **multiple open Ausleihen** simultaneously, distinguished by Anlass + Datum.
- **Vier-Augen-Rückgabe**: the borrower cannot confirm their own return. A different signed-in club member taps every returned Material and confirms; both names land in the log.
- **Teilrückgabe**: returning some items but not all is allowed — the Ausleihe stays open with the missing Materialien.
- **Fuzzy-Suche beim Hinzufügen**: as the borrower types code characters, candidates narrow. Once ≤ 6 remain, they appear as **Kacheln** with category icon + code; one tap adds the Material to the Ausleihe.
- A borrower has their own **Meine Ausleihen** view to consult during the event (so nothing gets left at the venue).

`Components.jsx` holds the atomic primitives (AppBar, Field, Input, Select, PrimaryButton w/ hero variant, SecondaryButton, AliasPill, ConditionBadge, LoanStatePill, …).

`App.jsx` wires routing and a tiny in-memory db so the prototype is a real click-through:

1. Login (any password works; you can pick which member you sign in as for the four-eyes demo) → lookup
2. Type a code (try `W-12`, `M-04`, `J-96/3`) → detail. Mark Zustand inline; an active Ausleihe is surfaced as a tap-through link.
3. Click **Verleih** in the nav → **+ Neue Ausleihe** → Anlass eingeben → weiter zum Material-Hinzufügen.
4. Type `9`, then `96`, then `96/3` to see the search progressively narrow: zuerst nur die Zahl, dann Kacheln zum Antippen. Tap a tile to add it.
5. **Fertig** → SessionScreen with the contents of your Ausleihe.
6. Want to test the four-eyes return? **Abmelden**, log in as a *different* member, open Verleih → Alle offenen → Rückgabe prüfen. Check off some/all Materialien and confirm.
7. **Hinzufügen** in the nav opens the create form. Try a colliding code like `W-12` to see the inline error pattern.

## Speculative additions (clearly flagged)

Forward-looking and not in the Django templates today:

- The whole **session-based lending flow** (`VerleihHomeScreen`, `NewSessionScreen`, `AddItemSearchScreen`, `SessionScreen`, `CheckInScreen`, `LoanStatePill`).
- The **four-eyes return** pattern (banner, disabled state when borrower is signed in, partial-return support).
- The **narrowing-tile search** with the count-only intermediate state.
- The **condition mark grid** on item detail — inline 72px buttons to retag `Zustand` without leaving the screen.
- **Category icons** (`CategoryIcon.jsx`) — placeholders only; not in the codebase.

These set the visual direction for when the team builds them.

## What was deliberately not modelled

- **Lending check-in/check-out.** The `Loan` model exists, but no template, view, or URL points at it yet (per `CLAUDE.md`). The lending screens are out of scope until the codebase ships them.
- **Stocktake workflow.** Planned in `STRATEGY.md` but no model, view, or template yet.
- Anything in the Django admin (`items/admin.py`). The admin uses Django's stock UI.

## Files

- `index.html` — entry point, mounts `<App />`.
- `styles.css` — UI-kit-scoped styles, imports `colors_and_type.css`.
- `CategoryIcon.jsx` — SVG glyphs for Florett / Degen / Säbel / Maske / Jacke / Hose / Handschuh / Plastron.
- `Components.jsx` — atomic primitives.
- `Screens.jsx` — one component per screen.
- `App.jsx` — routing + seed data (members, materials, sessions).

## How to run

Just open `index.html`. Babel transpiles the JSX in the browser; no build step.
