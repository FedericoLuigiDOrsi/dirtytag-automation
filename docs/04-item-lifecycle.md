<img src="../assets/chapter-04.svg" alt="Chapter 4: Item lifecycle" width="100%">

<sub>🏠 [Index](../README.md) · ← [3. Data model](03-data-model.md) · → [5. Operations](05-operations.md)</sub>

Every item has one `Product_Status`. Workflows, automations and the Control Tower all decide what to do by reading it, so the life of an item is a state machine.

## Main path and returns

```mermaid
stateDiagram-v2
    [*] --> RAW_WAITING: catalogued
    RAW_WAITING --> RAW_PROCESSED: photos linked and checked
    RAW_PROCESSED --> AI_GENERATED: listing photos ready
    AI_GENERATED --> LISTING_READY: a person approves the photos
    RAW_PROCESSED --> LISTING_READY: draft confirmed by a person
    LISTING_READY --> LISTING_DONE: export confirmed, item online
    LISTING_DONE --> SOLD: sale recorded
    SOLD --> ARCHIVED: closed

    LISTING_READY --> AI_GENERATED: photo approval undone
    LISTING_READY --> RAW_PROCESSED: photos regenerated or rechecked
    LISTING_DONE --> LISTING_READY: withdrawn, to republish
    SOLD --> LISTING_DONE: sale cancelled before shipping
    SOLD --> RAW_WAITING: return received
    ARCHIVED --> RAW_WAITING: reopened

    RAW_PROCESSED --> ERROR: a step failed
    AI_GENERATED --> ERROR
    ERROR --> RAW_PROCESSED: fixed, back in the flow
    classDef focal fill:#CC0000,stroke:#CC0000,color:#FFFFFF
    class LISTING_READY focal
    class SOLD focal
```

`ERROR` in the diagram groups several real states (AI error, general error, listing error, to check). Each has its own way back.

## Who moves each step

| Step | Moved by | Fields that move together |
|---|---|---|
| new → `RAW_WAITING` | Control Tower catalogue form | identity, prices, state |
| `RAW_WAITING` → `RAW_PROCESSED` | photo check (Control Tower or photo pipeline) | photo ids, photo count, folder |
| → `AI_GENERATED` | photo workflows | generated image links, quality check set to pending |
| → `LISTING_READY` | a person in the Control Tower | quality check approved |
| `LISTING_READY` → `LISTING_DONE` | export batch confirmed in the Control Tower | published flag, listed date |
| `LISTING_DONE` → `SOLD` | Airtable automation when a sale row is created | logistics status set to "to pack" |
| `SOLD` logistics | Airtable automation from the packing board | to pack → packed → shipped, shipping date |
| `SOLD` → `RAW_WAITING` | Airtable automation when a return row is created | return reintegrated, logistics returned |

## Why the returns are designed, not improvised

Real operations go backwards: a photo is wrong after approval, a sale is cancelled, a parcel comes back. Each way back is written down as a procedure with every field that must move together, because moving only the state leaves the item in a combination no workflow expects. For example a return does not just set the state back: it reintegrates the return status, resets logistics and makes the item ready to list again, in one automation.

There is also a list of things that are never done, such as moving an item to a state its fields cannot support.
