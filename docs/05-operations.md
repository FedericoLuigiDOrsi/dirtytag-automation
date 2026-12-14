<picture>
  <source media="(prefers-color-scheme: light)" srcset="../assets/chapter-05-light.svg">
  <img src="../assets/chapter-05-dark.svg" alt="Chapter 5: Operations running in parallel" width="100%">
</picture>

<sub>🏠 [Index](../README.md) · ← [4. Item lifecycle](04-item-lifecycle.md) · → [6. Where AI is used](06-ai.md)</sub>

At any moment several workflows are running independently. They never call each other directly for state: they coordinate through Airtable, each one picking only the records in the state it owns. This is what lets them run in parallel without stepping on each other.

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
| Vinted export | webhook from the review app | Builds the listing file for the selected SKUs, puts photos on R2, answers with a job id |
| Catawiki export | webhook from the review app | Builds the 72-column Catawiki CSV for the selected SKUs |
| Flat-lay and worn photo orders | webhook from the review app | Generates listing photos with an image model, with a quality gate |
| Photo-to-listing (sandbox) | webhook from the iPhone app | Upload, SKU reservation, catalogue draft, photo check |
| Airtable automations | record changes | Sale → sold and to pack; return → back to the start; packing board → logistics status; photo approve and regenerate buttons |

## A day in the system

<img src="../assets/heartbeat.svg" alt="A day in the system: frequent workflows as pulses, daily ones lighting up when the cursor passes" width="100%">

## One item, from the box to the sale

<img src="../assets/fig-5-sequence.svg" alt="Thirteen exchanges between the operator, the review app, Airtable, n8n, the AI gateway and the marketplace, from cataloguing to the recorded sale, with the daily price loop." width="100%">

## Why coordination goes through the data

If workflows called each other, a failure in one would stop the chain and a change in one would ripple into the others. With Airtable in the middle, each workflow only needs to know the states it reads and the fields it writes. That contract is written per workflow in the repository, field by field, and re-read against the live system when something changes.
