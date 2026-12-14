<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/hero-still.png">
    <img src="assets/hero.gif" alt="DirtyTag: an automated operating system for second-hand resale. One t-shirt moves through the system: a person catalogues it, photos are linked by SKU, edited and approved by a person, the AI reads the photos and fills the semantic fields from a closed vocabulary, code writes the listing text, the item is published, a price is proposed and approved by a person, then it is sold." width="100%">
  </picture>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/n8n-0D0D0D?style=flat-square&logo=n8n&logoColor=white" alt="n8n"> <img src="https://img.shields.io/badge/Airtable-0D0D0D?style=flat-square&logo=airtable&logoColor=white" alt="Airtable"> <img src="https://img.shields.io/badge/Vercel-0D0D0D?style=flat-square&logo=vercel&logoColor=white" alt="Vercel"> <img src="https://img.shields.io/badge/Cloudflare_R2-0D0D0D?style=flat-square&logo=cloudflare&logoColor=white" alt="Cloudflare R2"> <img src="https://img.shields.io/badge/Gemini-0D0D0D?style=flat-square&logo=googlegemini&logoColor=white" alt="Gemini"> <img src="https://img.shields.io/badge/Claude_Code-0D0D0D?style=flat-square&logo=claude&logoColor=white" alt="Claude Code"> <img src="https://img.shields.io/badge/Python-0D0D0D?style=flat-square&logo=python&logoColor=white" alt="Python"> <img src="https://img.shields.io/badge/TypeScript-0D0D0D?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript"> <img src="https://img.shields.io/badge/Telegram-0D0D0D?style=flat-square&logo=telegram&logoColor=white" alt="Telegram">
</p>

<p align="center"><i>Federico Luigi D'Orsi, management engineer · December 2026</i></p>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg">
  <img src="assets/stats-dark.svg" alt="Manual desk work per item from 15-25 minutes to about 90 seconds (estimate, photography excluded); about EUR 0.90 AI cost per item (estimate); 2,546 items tracked (24 Oct 2026); 169 items fixed after reading 2,545." width="100%">
</picture>

## 📄 Abstract

DirtyTag is a second-hand clothing business I run alone: vintage pieces bought in lots, catalogued, photographed, listed on marketplaces (Vinted first, Catawiki through CSV), sold, packed and shipped one by one. Every step used to be manual, and with one person the real bottleneck is attention, not machine capacity.

This repository documents the system I designed to run it. Airtable is the single source of truth; n8n runs a set of workflows in parallel, on schedules and on webhooks; small services handle images; an internal web app, the review app, is where a person reviews and approves; AI models are used only where something must be interpreted, and every decision with money attached stays with a person. The code was written with **Claude Code** under my direction.

Manual desk work per item went from 15-25 minutes to about 90 seconds, at about EUR 0.90 of AI cost per item (estimates, photography excluded; details and sources in [chapter 9](docs/09-results-and-limits.md)).

The pricing engine ([appendix B](workflows/pricing-engine)) was also the subject of a master's thesis in management engineering that I co-supervised, which was awarded the highest marks.

## 🗺️ The system at a glance

<img src="assets/fig-0-overview.svg" alt="Overview: intake feeds Airtable; n8n workflows call AI vision, AI images and deterministic code; a person approves in the review app; exports go to Vinted and Catawiki; a browser extension reads views and likes." width="100%">

## 📚 Contents

| | Chapter | What it covers |
|---|---|---|
| 🧭 1 | [Context and problem](docs/01-context.md) | The business, the manual chain, where time, errors and mental load came from |
| 🏗️ 2 | [Architecture and infrastructure](docs/02-architecture.md) | Principles, component map, every layer and why that tool, integration patterns, environments |
| 🗃️ 3 | [Data model](docs/03-data-model.md) | Tables and relations, field families on an item, rules that keep data clean |
| 🔁 4 | [Item lifecycle](docs/04-item-lifecycle.md) | The state machine of an item, who moves each step, designed ways back |
| ⚙️ 5 | [Operations running in parallel](docs/05-operations.md) | Every workflow and automation with its trigger, a day in the system, one item from box to sale |
| 🧠 6 | [Where AI is used, and where it is not](docs/06-ai.md) | Vision, image generation, text, pricing; prompt design; cost per item |
| 🛡️ 7 | [Reliability](docs/07-reliability.md) | Error paths, alerts, recovery, sandbox, rollback, known limits |
| 🛠️ 8 | [How I build it](docs/08-how-i-build.md) | Brief, Claude Code, review, verification on real data, the repository as memory |
| 📊 9 | [Results and limits](docs/09-results-and-limits.md) | Numbers with their sources, what changed, what is not done yet |
| 🏷️ A | [Semantic labeller workflow](workflows/semantic-labeller) | A real n8n production workflow, 45 nodes, identifiers removed |
| 💶 B | [Pricing engine workflow](workflows/pricing-engine) | A real n8n production workflow, 17 nodes, identifiers removed |
| 🧽 C | [`tools/sanitize_n8n.py`](tools/sanitize_n8n.py) | How the workflows were cleaned for publishing, and checked afterwards |

## ⏱️ In motion

<img src="assets/heartbeat.svg" alt="A day in the system: frequent workflows as pulses, daily ones lighting up when the cursor passes" width="100%">

Every workflow coordinates through Airtable, so they all run at the same time without calling each other. Details in [chapter 5](docs/05-operations.md).

## 🧩 Five design choices

1. **AI interprets, code and people decide.** The vision model returns tags from a closed list; texts are composed by code; prices are proposed by a deterministic classifier and approved by a person.
2. **Coordination through data, not through calls.** Each workflow reads the states it owns in Airtable and writes only its fields, so workflows run in parallel without depending on each other.
3. **Never overwrite a person.** Automated writers fill only empty fields; raw photos are never modified.
4. **Every failure leaves a trace.** Error branch, log row, item marked as failed, Telegram alert.
5. **Every AI call has a cost line.** Tokens per item are logged, so cost per item is measured.

## 🔒 About this repository

> [!NOTE]
> The production repository, the Airtable base and the review app code are private. What is here describes the system as it runs, and the two workflows are real production exports: ids, hosts and credentials are replaced with placeholders (`appID_1`, `tblID_2`, `host-1.example`), and some business rules are shortened. Notes inside the workflows are in Italian, the language I work in.
