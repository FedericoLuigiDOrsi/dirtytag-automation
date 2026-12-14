<img src="../assets/chapter-05.svg" alt="Chapter 5: Operations running in parallel" width="100%">

<sub>🏠 [Index](../README.md) · ← [4. Item lifecycle](04-item-lifecycle.md) · → [6. Where AI is used](06-ai.md)</sub>

At any moment several workflows are running independently. They never call each other directly for state: they coordinate through Airtable, each one picking only the records in the state it owns. This is what lets them run in parallel without stepping on each other.

<img src="../assets/heartbeat.svg" alt="A day in the system: frequent workflows as pulses, daily ones lighting up when the cursor passes" width="100%">

## What runs, and when

| Operation | Starts on | What it does |
|---|---|---|
| Photo editing worker (items) | every minute | Takes items queued for editing, sends photos to the editing service, saves versions to R2, records the outcome |
| Photo editing worker (drafts) | recurring | The same on catalogue drafts |
| Alert monitor | every 2 minutes | Watches the photo workers, the editing queue and the photo service health; alerts on Telegram, deduplicated |
| Semantic labeller | every 5 minutes, 5 items per run | AI vision on items never labelled, writes the semantic profile and the listing text ([Appendix A](../workflows/semantic-labeller)) |
| Worn photo sweep | every 15 minutes | Closes generated-photo jobs left orphaned |
| Pricing engine | every day at 06:00 | Classifies items on sale, queues price proposals ([Appendix B](../workflows/pricing-engine)) |
| Drive watch | every day at 07:30 | Checks that the Google Drive credential still answers |
| Vinted export | webhook from the Control Tower | Builds the listing file for the selected SKUs, puts photos on R2, answers with a job id |
| Catawiki export | webhook from the Control Tower | Builds the 72-column Catawiki CSV for the selected SKUs |
| Flat-lay and worn photo orders | webhook from the Control Tower | Generates listing photos with an image model, with a quality gate |
| Photo-to-listing (sandbox) | webhook from the iPhone app | Upload, SKU reservation, catalogue draft, photo check |
| Airtable automations | record changes | Sale → sold and to pack; return → back to the start; packing board → logistics status; photo approve and regenerate buttons |

## A day in the system

```mermaid
gantt
    title Scheduled work on a typical day (times indicative)
    dateFormat HH:mm
    axisFormat %H:%M
    section Every few minutes
    Photo editing worker, every minute     :active, 00:00, 24h
    Alert monitor, every 2 minutes         :active, 00:00, 24h
    Semantic labeller, every 5 minutes     :active, 00:00, 24h
    Worn photo sweep, every 15 minutes     :active, 00:00, 24h
    section Once a day
    Pricing engine                         :crit, 06:00, 20m
    Drive credential check                 :07:30, 5m
    section On demand
    Photo orders, exports, sales from the app :09:00, 10h
```

## One item, from the box to the sale

```mermaid
sequenceDiagram
    autonumber
    actor Op as Operator
    participant CT as Control Tower
    participant AT as Airtable
    participant N as n8n
    participant AI as AI gateway
    participant SE as Browser extension
    participant MK as Marketplace

    Op->>CT: catalogue the item
    CT->>AT: new item, RAW_WAITING
    Op->>AT: photos in a Drive folder per SKU, checked and linked
    Note over AT: RAW_PROCESSED
    Op->>CT: order listing photos
    CT->>N: photo order webhook
    N->>AI: image model, quality gate
    N->>AT: generated photos on R2, AI_GENERATED
    Op->>CT: approve photos
    CT->>AT: LISTING_READY
    N->>AI: every 5 minutes: vision on unlabelled items
    AI-->>N: JSON from a fixed vocabulary
    N->>AT: semantic profile + composed text, only empty fields
    Op->>CT: select items, export
    CT->>N: export webhook (SKUs)
    N->>AT: job record with the outcome
    N-->>CT: listing file, photos on R2
    Op->>MK: publish
    CT->>AT: LISTING_DONE
    loop every day
        SE->>AT: views and likes per listing
        N->>AT: 06:00 price proposals in the queue
        Op->>CT: approve or reject
        SE->>MK: apply approved prices
    end
    Op->>CT: record the sale
    CT->>AT: sale row
    AT->>AT: automation: SOLD, to pack
```

## Why coordination goes through the data

If workflows called each other, a failure in one would stop the chain and a change in one would ripple into the others. With Airtable in the middle, each workflow only needs to know the states it reads and the fields it writes. That contract is written per workflow in the repository, field by field, and re-read against the live system when something changes.
