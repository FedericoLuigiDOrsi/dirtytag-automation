<picture>
  <source media="(prefers-color-scheme: light)" srcset="../assets/chapter-04-light.svg">
  <img src="../assets/chapter-04-dark.svg" alt="Chapter 4: Item lifecycle" width="100%">
</picture>

<sub>🏠 [Index](../README.md) · ← [3. Data model](03-data-model.md) · → [5. Operations](05-operations.md)</sub>

Every item has one `Product_Status`. Workflows, automations and the review app all decide what to do by reading it, so the life of an item is a state machine.

## Main path and returns

<img src="../assets/fig-4-lifecycle.svg" alt="Seven states from RAW_WAITING to ARCHIVED, six designed ways back (approval undone, photos regenerated, withdrawn, sale cancelled, return received, reopened), a shortcut for confirmed drafts and an error state that returns to RAW_PROCESSED." width="100%">

`ERROR` in the diagram groups several real states (AI error, general error, listing error, to check). Each has its own way back.

## Who moves each step

| Step | Moved by | Fields that move together |
|---|---|---|
| new → `RAW_WAITING` | Review app catalogue form | identity, prices, state |
| `RAW_WAITING` → `RAW_PROCESSED` | photo check (Review app or photo pipeline) | photo ids, photo count, folder |
| → `AI_GENERATED` | photo workflows | generated image links, quality check set to pending |
| → `LISTING_READY` | a person in the review app | quality check approved |
| `LISTING_READY` → `LISTING_DONE` | export batch confirmed in the review app | published flag, listed date |
| `LISTING_DONE` → `SOLD` | Airtable automation when a sale row is created | logistics status set to "to pack" |
| `SOLD` logistics | Airtable automation from the packing board | to pack → packed → shipped, shipping date |
| `SOLD` → `RAW_WAITING` | Airtable automation when a return row is created | return reintegrated, logistics returned |

## Why the returns are designed, not improvised

Real operations go backwards: a photo is wrong after approval, a sale is cancelled, a parcel comes back. Each way back is written down as a procedure with every field that must move together, because moving only the state leaves the item in a combination no workflow expects. For example a return does not just set the state back: it reintegrates the return status, resets logistics and makes the item ready to list again, in one automation.

There is also a list of things that are never done, such as moving an item to a state its fields cannot support.
