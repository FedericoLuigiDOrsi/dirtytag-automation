<picture>
  <source media="(prefers-color-scheme: light)" srcset="../assets/chapter-02-light.svg">
  <img src="../assets/chapter-02-dark.svg" alt="Chapter 2: Architecture and infrastructure" width="100%">
</picture>

<sub>🏠 [Index](../README.md) · ← [1. Context](01-context.md) · → [3. Data model](03-data-model.md)</sub>

## Principles

1. **One source of truth.** Every item, state and decision lives in Airtable. Workflows, apps and services read and write there; none keeps its own copy of the truth.
2. **Orchestration separate from logic.** n8n decides *when* something runs and moves data between services. Logic that must be tested (text composition, pricing classification, access rules) lives in code with tests, and n8n calls it.
3. **Each tool where it is strongest.** Airtable for structured data a person can also read, n8n for schedules and webhooks, small services for image work, a web app for human review.
4. **Raw files are never overwritten.** Original photos stay where they were shot; every edited or generated image is a new file.

## Component map

<img src="../assets/fig-2-layers.svg" alt="Components by layer: people, capture (iPhone app, browser extension), web on Vercel (Review app, edge functions), core (Airtable, n8n), media services, storage (Drive, R2), external (AI gateway, Telegram, marketplaces)." width="100%">

And who talks to whom, with n8n at the centre. The review app also reads and writes Airtable through the edge functions; the browser extension sends views, likes and approved price changes the same way.

<img src="../assets/fig-2-n8n.svg" alt="n8n at the centre: orders from the iPhone app and the review app, state in Airtable, calls to the AI gateway and photo services, raw photos on Drive, edited images on R2, files to the marketplaces." width="100%">

## Layers

| Layer | Tool | Role | Why this tool |
|---|---|---|---|
| Data | **Airtable** | Single source of truth: items, catalogue drafts, sales ledger, queues, logs | A person can read and fix data without code; automations and formulas cover simple state changes |
| Orchestration | **n8n**, self-hosted in Docker on a VPS | Schedules, webhooks, calls to AI and services, writes back to Airtable | Visual workflows I can read at a glance, error workflows, retries, data tables for counters |
| Review and control | **Review app**, web app on Vercel | Where a person approves photos, texts and prices, prepares exports, records sales and packs orders | Decisions need a screen designed for them, not a spreadsheet |
| Server logic | **Edge functions** on Vercel | Pricing classifier, access rules per team member, publishing queue to a bulk-listing tool | Tested code close to the app; secrets stay on the server, never in the browser |
| Images | **Photo editing service** (Python) | Background, tone, framing per photo role; untouched labels and details | Image work does not belong inside n8n |
| Images | **Photo frame service** (Python) | Adds a light frame so every listing photo is unique | The marketplace flags duplicate photos; n8n's hardened Docker image cannot run this tool inside |
| Capture | **iPhone app** | Shoots photos with a role (front, back, label, detail), reserves the SKU on the server | SKUs written by hand were colliding |
| Signals | **Browser extension** | Reads views and likes of my own listings from my logged session, keeps a register of what is online | Demand signals for pricing without scraping from a server |
| Storage | **Google Drive** and **Cloudflare R2** | Drive for raw photos, R2 for every derived image | R2 gives public, stable image URLs for listing files |
| AI | **AI gateway** | One endpoint for vision models (Gemini) and image models (nano-banana) | One credential, one place to watch cost |
| Alerts | **Telegram bot** | Errors, stuck queues, services down | I see it on my phone, with the item and the step that failed |

## Integration patterns

- **Schedule plus gate.** A workflow wakes up on a timer and picks only the records that match a formula (state, empty fields, flags). A record that does not match is invisible to it. Example: the semantic labeller in [Appendix A](../workflows/semantic-labeller).
- **Webhook from the app.** The review app calls an n8n webhook with a list of SKUs; the workflow answers at once with a job id and writes the outcome on a job record. The app reads the job, so long work never blocks a page.
- **Queue for decisions.** Anything that needs a person (a price change, a photo order) becomes a row in a queue table. The person approves in the review app; only then the change is applied.
- **Error branch everywhere.** Every workflow that writes has an error path that logs the failure, marks the record and alerts on Telegram. See [7. Reliability](07-reliability.md).

## Environments

There is a production base and a sandbox base in Airtable. New flows (for example the photo-to-listing pipeline) run on the sandbox first. Workflow changes are tried on an inactive copy of the workflow before the real one is published, and every published change has a rollback file in the repository.
