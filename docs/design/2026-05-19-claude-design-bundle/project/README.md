# Fechten-Inventar Design System

A small design system for **Fechten-Inventar**, an inventory app for the fencing section of Hochschulsport Universität Göttingen. The system reflects what the codebase actually ships today — Django templates + Tailwind v4 utility classes + HTMX, system fonts, blue-600 primary, gray neutrals — rather than a bigger imagined brand world.

> This is a domain-specific webapp, not a marketed product. The visual language is intentionally utilitarian: the gear is the hero, the UI gets out of the way.

## Sources

- **GitHub repo:** [Antisthenes/fechten-inventar](https://github.com/Antisthenes/fechten-inventar) (`main`)
  - `app/templates/`, `app/items/templates/items/` — current Django templates
  - `app/items/forms.py` — `INPUT_CLASSES` defines the canonical input style
  - `app/items/models.py` — domain (Item, Alias, Loan, Condition)
  - `STRATEGY.md` — product narrative ("mobile-first capture", "aliases as a first-class concept")
  - `docs/brainstorms/` and `docs/plans/` — feature requirements & plans
- No Figma, no marketing site, no logo files exist yet.

Anyone iterating on this system should crawl the repo above; it is the source of truth.

## Product context

- **Who it's for:** members of the fencing club at Hochschulsport Universität Göttingen — a flat structure with no admin tier.
- **Primary job:** running periodic stocktake at the gear cabinet ("walk the cabinet, identify each item, record condition, attach aliases").
- **Secondary job:** check-in / check-out lending.
- **Core domain concepts:**
  - **Item** — one physical piece of gear. Has a `category` (jacket, mask, foil, glove…), `size`, `condition` (`Neu` / `Gut` / `Akzeptabel` / `Schlecht`), `notes`.
  - **Alias** — every item has 1+ codes; exactly one is canonical (★). Codes are uppercased, whitespace-stripped, unique globally. This is the load-bearing concept: it absorbs the messy historic naming from the spreadsheet era.
  - **Loan** — `item → borrower`, active while `returned_at IS NULL`.
- **Stack:** Django 5, Tailwind v4 (standalone binary via `django-tailwind`), HTMX, SQLite. No Node, no JS build step.
- **Language:** the entire UI is in **German**, informal **"du"** form.

## Content fundamentals

**Voice — German, second-person singular ("du"), gentle, club-mate tone.**
Examples from the live UI:

- _"Vielen Dank für deine Registrierung. Eine Vereinsadministratorin oder ein Vereinsadministrator prüft dein Konto und schaltet es frei."_ (signup_pending.html)
- _"Bitte einen Code eingeben."_ (item_lookup.html)
- _"Bereits ein Konto? Anmelden"_ (signup.html)
- _"Noch kein Konto? Registrieren"_ (login.html)
- _"'{CODE}' ist bereits ein Code für {item}."_ (forms.py — validation)

**Style rules in practice:**

- **Domain word is "Material".** Use **Material** as the primary noun for the gear the app manages — it's how the club already talks about it. Use **Gegenstand** as an acceptable fallback when a single individual piece needs to be named and "Material" reads as too collective. **Never** use the English loanword "Item" in user-facing copy. (The Django model class `Item` keeps its name in code; only the UI text changes.)
  - Examples: `Material hinzufügen`, `Material suchen`, `Kein Material mit diesem Code gefunden`, `Material ausleihen`. Fallback: `Gegenstand nicht gefunden`, `Der gesuchte Gegenstand existiert nicht`.
- Always **du / dein**, never **Sie / Ihr**. The product is for clubmates, not customers.
- **Gender-fair phrasing** when roles appear: _"Eine Vereinsadministratorin oder ein Vereinsadministrator…"_ (rather than the masculine generic).
- **Verbs as labels** for primary actions: `Anmelden`, `Abmelden`, `Hinzufügen`, `Suchen`, `Anlegen`. One-word imperatives where possible.
- **Field labels are nouns**, capitalised in the German way: `E-Mail`, `Passwort`, `Kategorie`, `Größe`, `Zustand`, `Notizen`, `Hauptbezeichnung`, `Weiterer Code`.
- **Errors are direct, never apologetic.** `Kein Item mit diesem Code gefunden.` not `Leider konnten wir…`. They use `Bitte` for prompts but never for failures.
- **No emoji** in product copy. The one ★ in `item_detail.html` is the canonical-alias marker — it's a glyph, not decoration.
- **Sentence case for body**, **Title-Case-Verb for buttons** (`Anlegen`, `Suchen`, `Konto anlegen`).
- Required fields are flagged with a trailing ` *`.

## Gym ergonomics — the load-bearing constraint

**99 % of Verleih, Rückgabe und Inventur passieren am Mobiltelefon** — confirmed with the product owner. Mobile is the *primary* canvas; desktop just inherits. Every visual decision below answers to this constraint first:

- **Mobile shell:** thin top bar (Brand + Avatar-Knopf, der gleichzeitig der Abmelden-Knopf ist) plus eine **Bottom-Tab-Bar** mit drei Tabs (Suchen / Verleih / Hinzufügen). Persistent, daumen-erreichbar, idiomatisch.
- **Sticky-Aktion:** auf aktionsintensiven Screens (Korb füllen, Rückgabe prüfen, Ausleihe abschließen) klebt der primäre CTA in einer Bar **oberhalb der Tab-Bar**. Der Daumen findet die Aktion ohne zu scrollen; der Inhalt scrollt dahinter.
- **Safe-Area-Handling:** `viewport-fit=cover` + `env(safe-area-inset-top/bottom)` Padding auf App-Bar und Tab-Bar — die Tab-Bar sitzt komplett über dem iOS Home-Indicator, die Top-Bar unter der Notch.
- **Dynamic viewport:** Heights nutzen `100dvh` statt `100vh`, damit die Layouts mit der ausklappenden Mobile-Browser-Chrome ruhig bleiben.
- **Type taper:** H1 ist auf Mobile eine Stufe kleiner (26 / 32) als auf >= 600 px (30 / 40). Body bleibt 17.
- **Hit-Targets:** Primäre Buttons 56 px, Hero-Buttons 72 px, Tab-Bar-Buttons mind. 64 px, Avatar 44 px. Nichts Interaktives unter 44 px.
- **Borders carry the load — 2 px, not 1 px.** Inputs, sekundäre Buttons, Alias-Pills, Session-Rows, Tab-Bar-Trenner. Hairlines (`gray-200`) sind rein strukturell; alles Tippbare hat eine 2-px-Kante.
- **Bold over decorative.** Überschriften `font-semibold` bis `font-bold`. Labels `font-medium`. Keine dünnen Schnitte.
- **High-contrast pairings.** `gray-900` auf weiß für Primärtext, Weiß auf Fechtgrün für Primäraktionen. Kein Mid-Grey-Body auf Hellem.
- **One thing per screen.** Formulare sind einspaltig; Primäraktionen stehen alleine; Sekundär-Actions konkurrieren nie in der Größe.
- **Outdoor-readable color use.** Conditions (Neu/Gut/Akzeptabel/Schlecht) sind gesättigt genug, um bei Tageslicht durchs Hallenfenster zu lesen.

Im Zweifel: **größer, fetter, deutlicher.** Das ist kein Schreibtisch-Produkt.

## Visual foundations

The system is deliberately spare and utilitarian. Everything below is observable in the current Django templates, retuned for gym ergonomics.

**Color**

- **Page** is `gray-50` (`#f9fafb`). **Surfaces** (nav, cards, inputs) are white.
- **Primary** is **Fechtgrün** (`--primary-600` = `#0e5260`) — a deep petrol teal picked to stand apart from the default Tailwind/Bootstrap blue that ships in every prototype. Hover lifts to `--primary-700` (`#0a3f4b`); focus ring is a 3px translucent `--primary-500`.
- **Borders** are `gray-200` for hairlines (structural dividers, nav underline) and `gray-300` for input borders. **Input borders are 2px** — the original 1px reads as fragile in a busy environment.
- **Text** is `gray-900` for body, `gray-700` for muted, `gray-600` for labels and uppercase section heads.
- **Errors** use `red-50` background, `red-300` border, `red-600 / red-700` text. There is no warning yellow in the current UI.
- **Condition colors** (Neu/Gut/Akzeptabel/Schlecht) are an additive layer in this design system — green → green → amber → red — added because the model has the field but the templates don't yet render it as a pill. See `colors_and_type.css`.
- **No gradients, no glassmorphism, no shadows on surfaces** in the source. The one elevation tier is the nav's bottom border.

**Type**

- **Font:** Tailwind's default sans stack — `ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, …`. **System fonts only, by design** — confirmed with the product owner. Do not introduce a webfont in this system; new screens should inherit the stack from `--font-sans`.
- **Scale:** 13 (helper / errors) → 15 (labels, nav) → 17 (body) → 20 (nav brand) → 30 (form h1) → 40 (item-detail h1). One notch larger than the original Tailwind defaults to suit arm's-length reading.
- **Weights:** 400 body, 500 labels, 600 headings + primary buttons, **700 for hero/one-handed action buttons**. No thin or light weights anywhere.
- `tracking-wide` + `uppercase` is the section-label treatment (`Codes`, `Kategorie`, `Zustand`, `Notizen`).
- **Monospace** is reserved for alias codes — they're identifiers, not prose.

**Layout**

- **Mobile-first** is the load-bearing layout commitment (see *Gym ergonomics* above). Single-column up to `max-w-3xl` (768 px) on tablet/desktop, full width with 16 px gutters on phones.
- **Top app bar** is `border-b 2px gray-200`, ~56 px tall + safe-area top: Brand links, Avatar rechts (Avatar = tap-to-logout).
- **Bottom tab bar** is the primary navigation: drei Tabs (Suchen / Verleih / Hinzufügen) im 3-Spalten-Grid, ~68 px hoch + safe-area-bottom, 2-px-Top-Border. Aktiver Tab: 3-px gray-900 Top-Border + `font-bold` Label.
- **Sticky-Aktion-Zone** sitzt fixed am unteren Viewport-Rand, **oberhalb** der Tab-Bar, mit 2-px-Top-Border. Trifft die `:has(.fi-sticky-action)`-Selector und reserviert automatisch genug Bottom-Padding auf `.fi-main`, damit kein Inhalt unter der Zone verschwindet.
- **Forms are vertical stacks** — `gap: 24px` zwischen Gruppen, `gap: 18px` zwischen Feldern.
- **No two-column form layouts.** Detail-View benutzt 2-Spalten-`dl` nur ab `sm:` (600 px).

**Shape & elevation**

- **Border radius:** `--radius-md` (6px) for buttons and inputs — a touch softer than the original 4px so 56–72px targets don't read as bricks. `--radius-sm` (4px) for pills and small chrome. `--radius-pill` (999px) for condition badges only.
- **Shadows:** none on cards or buttons — borders do the elevation work.
- **Borders carry the structural weight** — the canonical-alias pill is signalled by promoting its border from `gray-300` to `gray-900` and weight to `font-semibold`. Same trick on the secondary button (2px gray-900 border, white fill). That's the elevation system.

**Backgrounds & imagery**

- **No imagery, no illustrations, no full-bleed photos, no hero patterns.** This is a deliberate property of the product — gear is identified by its code, not by stock photography.
- If imagery is ever added, the most likely place is item photos on the detail view (member-uploaded, cropped square, on `gray-50`). It is not in the codebase yet.

**Motion**

- **No transitions, no animations in CSS or JS.** HTMX provides default fades on swaps; that's the entire motion budget.
- **Hover:** `hover:underline` for text links; `hover:bg-blue-700` for primary buttons. Nothing scales, nothing fades.
- **Press:** no explicit press state — default browser behaviour.
- **Focus:** 2px `ring-blue-500` on inputs. Buttons inherit the browser focus ring (not overridden in source).

**Transparency, blur, gradients**

- None used. The system treats opacity as a non-tool today.

**Iconography**

- See [ICONOGRAPHY](#iconography) below — the short version is: **there are no icons in the source.**

## Iconography

**State of the source:** the live templates ship **zero icons, zero SVGs, zero icon fonts, zero illustrations**. The one glyph in use is the **★** character on the canonical-alias pill in `item_detail.html`. Logos: none. Favicon: none.

**Approach for this system: custom SVGs, kept minimal.**

Fencing-gear categories (Florett, Degen, Säbel, Maske, Jacke, Hose, Handschuh, Plastron) don't match any premade icon set — confirmed with the product owner. The kit ships a **first-pass custom set** in `ui_kits/inventory_app/CategoryIcon.jsx` and previewed in `preview/category-icons.html`. The set is intentionally geometric: 1.75 px stroke, `currentColor`, 24 × 24 viewBox, legible at 24 px and 48 px. Treat them as a starting point — iterate, don't reach for Lucide or other premade sets as a substitute.

For anything _not_ a fencing-gear category (e.g. a search-glass affordance, a `+`, an `←`), keep the count low. If a non-domain icon is truly needed:

- Prefer drawing it inline in SVG at the same stroke weight (1.75 px, round caps, `currentColor`) so it sits next to the category icons.
- Use plain text where possible (`+ Material hinzufügen`, `← Zurück zum Verleih`).
- **Do not** introduce Lucide / Heroicons / Phosphor wholesale — the visual vocabulary stays narrow.
- **Do not** introduce emoji. The codebase doesn't use them and the tone is utilitarian. (An earlier prototype used a 👁 👁 pair in the four-eyes banner; that was removed at the team's request — the banner now relies on a thick left border + bold heading instead.)
- **Do not** introduce Unicode geometric shapes beyond ★ — they read as decoration in a UI that has none.

**Logo.** No logo exists. The wordmark in `base.html` is plain text: `Fechten-Inventar`, in the default sans, `text-lg font-semibold`. The UI kit treats that as the canonical lockup. We added a small mark in `assets/logo-mark.svg` — two crossed foils inside a rounded square — as an optional component for places that genuinely need a square avatar (favicon, mobile app icon). **Please confirm whether you want any logo work; this is the first attempt and is easy to throw away.**

## Index

| File | What's in it |
| --- | --- |
| `README.md` | This document. |
| `SKILL.md` | Cross-compatible skill manifest for Agent Skills. |
| `colors_and_type.css` | CSS custom properties for the full token system + element-level defaults. |
| `assets/` | Logo mark, favicon, condition glyphs. |
| `preview/` | Single-purpose preview cards that populate the Design System tab. |
| `ui_kits/inventory_app/` | High-fidelity recreation of the Fechten-Inventar Django app as JSX components + a click-thru `index.html`. |
| `app/` | Imported source from the GitHub repo (read-only — for reference). |

## Caveats & open questions

- The condition-badge pill (Neu / Gut / Akzeptabel / Schlecht) is a **first-class pattern** in this system per design direction — use it wherever `Zustand` is rendered. The Django template currently shows plain text; new screens should render the badge.
- The lending UI in `ui_kits/inventory_app/` is **a forward-looking proposal** — the `Loan` model exists but no template / view / URL touches it yet (see `STRATEGY.md`'s "Lending" track). The mocks here set the visual direction for when the team builds it. The proposed model is **session-based**: an *Ausleihe* groups multiple Materialien under an Anlass; returns follow the **four-eyes principle** (a different signed-in member must confirm), and partial returns are allowed (the Ausleihe stays open with missing Materialien).
- No imagery, no Hochschulsport Universität Göttingen branding is included — the product team can layer that on if/when needed.
- **No dark mode** is implemented or planned in the source. The token system is single-mode.
- **Logo mark** (crossed foils, blue-600 square in `assets/logo-mark.svg`) is approved as the symbol; the wordmark remains the canonical lockup.
