---
name: fechten-inventar-design
description: Use this skill to generate well-branded interfaces and assets for Fechten-Inventar (the inventory app for the fencing section of Hochschulsport Universität Göttingen), either for production or throwaway prototypes/mocks/etc. Contains essential design guidelines, colors, type, fonts, assets, and UI kit components for prototyping.
user-invocable: true
---

Read the `README.md` file within this skill, and explore the other available files.

Key files:

- `README.md` — full design system reference: product context, content fundamentals (voice is German, informal "du"), visual foundations (utilitarian, blue-600 / gray, system fonts, no shadows, no emoji, no imagery), iconography.
- `colors_and_type.css` — CSS custom properties for the full token system, plus element-level defaults you can extend.
- `ui_kits/inventory_app/` — high-fidelity React recreation of the Django app as a click-thru prototype. Pull components from here for new mocks.
- `preview/` — single-purpose preview cards documenting each subsystem (colors, type, components, errors). Useful when looking up a specific token or pattern.
- `assets/logo-mark.svg` — proposed (not canonical) mark for places that need a square logo. The canonical lockup is the text wordmark `Fechten-Inventar`.
- `app/` — read-only mirror of the source Django repo (`Antisthenes/fechten-inventar`). Treat it as ground truth.

If creating visual artifacts (slides, mocks, throwaway prototypes, etc), copy assets out and create static HTML files for the user to view. Import `colors_and_type.css` rather than hand-coding hex values. If working on production code, copy assets and read the rules here to become an expert in designing with this brand.

If the user invokes this skill without any other guidance, ask them what they want to build or design, ask some questions, and act as an expert designer who outputs HTML artifacts _or_ production code, depending on the need.

Key constraints to respect:

- **Language:** German UI, informal "du" form. Domain word `Item` stays in German. Errors are direct, no apologies.
- **Type:** system font stack only — **never** introduce a webfont.
- **Visual:** utilitarian. No gradients, no shadows on cards (borders do the elevation work), no emoji, no decorative SVGs, no illustrations.
- **Color:** blue-600 primary, gray neutrals, red for errors. Conditions (Neu/Gut/Akzeptabel/Schlecht) are green→amber→red.
- **Layout:** mobile-first, single column up to `max-w-3xl` (768px).
- **Radius:** `--radius-sm` (4px) almost universally.
- **Iconography:** none in source; if you need icons use Lucide via CDN, sparingly, and flag substitutions.
