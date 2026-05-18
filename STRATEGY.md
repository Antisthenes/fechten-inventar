---
name: Fechten-Inventar
last_updated: 2026-05-06
---

# Fechten-Inventar Strategy

## Target problem

Fencing gear at Hochschulsport Universität Göttingen has no stable identity: the same item appears under different names across spreadsheet versions, so neither lending history, condition, nor an honest count survives over time. Excel can't carry that identity, and the inconsistent naming is what made it unmanageable.

## Our approach

Build a small, domain-specific webapp shaped around the real workflow — gear-in-hand, messy names, fencing-specific attributes — instead of bending the workflow to fit a generic inventory tool. Two load-bearing commitments: aliases as a first-class concept (so messy naming is absorbed, not fought), and mobile-first capture (so identification and condition checks happen at the cabinet, not later at a desk).

## Who it's for

**Primary:** Club members at the Hochschulsport fencing operation (flat structure, no admin tier) — they're hiring Fechten-Inventar to run a periodic stocktake: walk the cabinet, identify each item with the help of aliases, and record condition and state of repair so the inventory survives between sessions. Lending check-in/out is supported but secondary.

## Key metrics

- **Time to complete a full stocktake** — wall-clock from start to finish of one stocktake session. Requires modeling stocktake sessions; not measurable yet.
- **Aliases collapsed onto canonical items** — count of aliases attached to existing items; signal that the alias mechanism is absorbing the messy naming. Lives in DB on the Item/alias model (not yet built).
- **Items with fresh condition data** — share of items whose condition was reviewed within the last N months. Requires a `condition_updated_at` field on `Item` (not yet on the model).

## Tracks

### Item identity

Canonical names, aliases, merge/split, and history that survives across stocktake sessions.

_Why it serves the approach:_ The alias commitment lives here — without stable identity, every other track is built on sand.

### Stocktake workflow

Mobile-first flow for walking the cabinet: marking items found vs. unknown, capturing condition, attaching new aliases as they surface.

_Why it serves the approach:_ The primary JTBD. Capture happens where the gear is, which is the whole point of choosing mobile.

### Lending

Check-in/check-out for members borrowing gear, building on the identity foundation.

_Why it serves the approach:_ Secondary today, but only viable once items have stable identity. Sequencing matters: lending records that point at unstable names recreate the original Excel problem.

### Condition & repair tracking

Recording damage, repair status, and retirement decisions so the inventory reflects what's actually usable.

_Why it serves the approach:_ Closes the loop between stocktake and reality. A "fresh" inventory that ignores broken gear is just a list, not a working inventory.
