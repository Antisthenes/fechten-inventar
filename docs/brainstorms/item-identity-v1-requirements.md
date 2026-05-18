---
date: 2026-05-17
topic: item-identity-v1
---

# Item Identity v1

## Summary

Replace the current "type with count" data model with per-piece identity: one row per physical fencing item, each with a canonical human-readable name plus a set of unique alias codes that match what is written on the gear. v1 supports creating items with their initial aliases and looking them up by any code; nothing else.

---

## Problem Frame

The fencing inventory at Hochschulsport Göttingen has lived in Excel until now. Across spreadsheet generations, items lost continuity: the same physical jacket appeared under "96/3" in one sheet, "3/HR" in another, and "Linkshändermaske groß #2" in a third — and there was no mechanism to recognize them as the same piece. Lending history, condition trends, and even an honest count of what is physically in the cabinet did not survive the transitions.

The current Django model treats `Item` as a *type with a count* (`quantity = PositiveIntegerField`), which makes per-piece history impossible. A jacket with a torn collar and a jacket in good shape cannot be distinguished if they share an Item row. Aliases as a free-text afterthought would not help: without a stable per-piece row to anchor them to, codes drift right back into the same Excel chaos.

The cabinet itself already encodes identity: most pieces have one or more codes written on them in marker. v1 makes that physical truth the system's primary identifier.

---

## Key Flows

- F1. **Add a piece to the inventory**
  - **Trigger:** A member identifies a piece not yet in the system (during stocktake, or when new gear arrives).
  - **Steps:** Member opens the create-item view, enters the canonical name and category, optionally fills in size, condition, notes, and one or more alias codes read off the gear. Submits.
  - **Outcome:** A new Item exists with the supplied attributes and aliases. Each alias code is unique across the inventory.
  - **Covered by:** R1, R2, R3, R4, R5, R6, R7

- F2. **Find a piece by code**
  - **Trigger:** A member holds a piece of gear and wants to look up its record (during stocktake, return, or any time they want context).
  - **Steps:** Member opens the lookup view, types any code visible on the gear, submits.
  - **Outcome:** If exactly one Item has that code as an alias, the Item is shown. Otherwise, a "not found" result is shown.
  - **Covered by:** R7, R8, R9, R10

---

## Requirements

**Item model**
- R1. Each `Item` row represents exactly one physical piece of fencing gear. The `Item.quantity` field is removed; there is no quantity-greater-than-one concept.
- R2. Per-piece identity applies uniformly across all gear, including high-volume consumables (gloves, body cords, plastrons, plastrons-reservoir, etc.). Each individual piece gets its own row.
- R3. `Item` retains its existing per-piece attributes: `name` (canonical human-readable label), `category`, `size`, `condition`, and `notes` (free text). The `notes` field is the place for repair detail and other free-form context.
- R4. Creating an `Item` requires at least a canonical name and a category. Size, condition, notes, and aliases are optional at creation time (condition defaults to the existing model default).

**Aliases**
- R5. An `Item` may have zero or more associated aliases. Each alias is a short string code that physically appears on the gear (e.g., "96/3", "3/HR").
- R6. Alias codes are unique across the entire inventory: a given normalized code can be attached to at most one `Item`. Attempting to create an `Item` with an alias code that already exists fails with a clear error indicating which `Item` already holds that code.
- R7. Alias codes are stored as the user entered them (preserving the original form for display) but matched case-insensitively and with surrounding whitespace trimmed during both uniqueness checks and lookups.

**Lookup**
- R8. The system provides a lookup-by-code operation: given an alias code, it returns the matching `Item` if one exists.
- R9. If a lookup code has no matching alias, the lookup returns a "not found" result. v1 does not auto-offer to create a new `Item` from a failed lookup.
- R10. When displaying an `Item`, the canonical name is shown as the primary label; all aliases are displayed alongside.

---

## Acceptance Examples

- AE1. **Covers R7, R8.** Given an Item named "Herrenjacke rechts mittel" with aliases `96/3` and `3/HR`. When a member looks up `  3/hr ` (extra whitespace, lower case), the lookup returns that Item.
- AE2. **Covers R6.** Given an existing Item with alias `96/3`. When a member tries to create a new Item with `96/3` as one of its aliases, the creation fails and the error names the existing Item that already holds that code.
- AE3. **Covers R9.** Given no Item has the alias `xyz-99`. When a member looks up `xyz-99`, the result is "not found". No new Item is offered or created.
- AE4. **Covers R3, R10.** Given an Item whose condition is `Schlecht` (Poor). When the Item is displayed, the `notes` field is visible alongside condition (so context like "Zipper needs changing" is immediately readable).

---

## Success Criteria

- A member can pick up any piece of gear with at least one code on it, type that code into the app, and reach the corresponding Item record in a single step.
- An Item created today can still be looked up by any of its original codes in a future stocktake, with no risk of being merged into or shadowed by another row.
- A downstream planner can implement v1 without re-deciding the identity model, the alias uniqueness rule, the lookup contract, or the v1 scope cuts.

---

## Scope Boundaries

- Mid-life alias operations on an Item: adding a new alias after creation, removing an alias, editing an alias (typo fix), or marking one alias as "current". All deferred.
- Merging two Items that turn out to be the same physical piece. Deferred.
- Splitting one Item into multiple Items. Deferred.
- Retiring, archiving, or marking-as-lost an Item that is no longer in the cabinet. Deferred.
- Type-level synonyms ("Maske" ≡ "Mask" ≡ "Helm") as a search mechanism separate from per-piece aliases. Out for v1.
- Future identification schemes (printed QR codes, serial numbers, RFID, NFC). Not supported in v1; only manually-written codes.
- Structured condition / repair tracking (typed repair states, repair history, scheduled maintenance). The `notes` field is the only mechanism in v1.
- The stocktake workflow UX itself — the screens, the walk-the-cabinet flow, the offline-tolerance question. Separate track.
- Lending check-in / check-out UX. Separate track.

---

## Key Decisions

- **Per-piece identity, not type-with-count.** Each physical piece gets its own row. Rationale: per-piece history (condition, repair, lending) is the whole point of this product. A quantity field structurally precludes that history.
- **Per-piece applies uniformly, including consumables.** Gloves and body cords each get their own row. Rationale: a single identity model is simpler than two; carving out consumables now would pre-empt v2 work without saving meaningful effort. Explicitly accepted as the right cost in dialogue.
- **Alias codes are unique system-wide.** Lookup is always single-result. Rationale: the codes on the gear are physically meant to be unique markers, and single-result lookup gives a clean one-handed phone UX. Rare legitimate collisions are resolved by writing a different code on the physical piece, not by adding ambiguity-handling UX.
- **Canonical name kept separate from aliases.** `Item.name` is a human-readable display label, not derived from any alias. Rationale: the canonical name is for humans scanning lists ("Herrenjacke rechts mittel"); aliases are for machine lookup ("3/HR"). They serve different jobs and conflating them costs readability.
- **No mid-life alias edits in v1.** Items and their initial aliases are write-once at creation. Rationale: the cheapest v1 that meaningfully beats Excel for the next stocktake. Edits, merges, retires, and additions all return in subsequent tracks once the foundation is stable.
- **Case-insensitive, whitespace-trimmed alias matching.** Rationale: codes are hand-written and typed under stocktake conditions; strict matching would create false negatives that look like bugs to the user.

---

## Dependencies / Assumptions

- The database has not yet been migrated from the initial schema (the project's first migration has not been run as of this brainstorm). Removing `Item.quantity` and adding the Alias relation is therefore a model change with no production data to migrate. If migrations have been run by the time this work begins, that assumption needs revisiting.
- The product currently has no views implemented (`items/views.py` is empty). The create-item and lookup-by-code flows in F1 and F2 will be the first views in the app; planning should account for that, including login/auth wiring.
- All current physical inventory is identified by codes written in marker. The data model is designed for that scheme only. Adding other schemes later (printed QR, RFID) is explicitly deferred and may require model extensions then.
