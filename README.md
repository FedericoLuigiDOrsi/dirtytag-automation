# DirtyTag: an automated operating system for second-hand resale

*Federico Luigi D'Orsi, management engineer. December 2026.*

## Abstract

DirtyTag is a second-hand clothing business I run alone: vintage pieces bought in lots, catalogued, photographed, listed on marketplaces (Vinted first, Catawiki through CSV), sold, packed and shipped one by one. Every step used to be manual, and with one person the real bottleneck is attention, not machine capacity.

This repository documents the system I designed to run it. Airtable is the single source of truth; n8n runs a set of workflows in parallel, on schedules and on webhooks; small services handle images; an internal web app, the Control Tower, is where a person reviews and approves; AI models are used only where something must be interpreted, and every decision with money attached stays with a person. The code was written with **Claude Code** under my direction.

Manual desk work per item went from 15-25 minutes to about 90 seconds, at about EUR 0.90 of AI cost per item (estimates, photography excluded; details and sources in [chapter 9](docs/09-results-and-limits.md)).

## The system at a glance

```mermaid
flowchart LR
    subgraph In["Intake"]
        P[Photos<br/>Drive, iPhone app]
        F[Catalogue form]
    end
    subgraph Core["Core"]
        A[(Airtable<br/>single source of truth)]
        N[n8n<br/>parallel workflows]
    end
    subgraph Intel["Interpretation"]
        V[AI vision<br/>closed vocabulary]
        G[AI images<br/>quality gate]
        C[Text composer<br/>deterministic code]
        PR[Pricing classifier<br/>deterministic code]
    end
    subgraph Human["Decisions"]
        CT[Control Tower<br/>approve photos, texts, prices]
    end
    subgraph Out["Market"]
        X[Exports<br/>Vinted, Catawiki]
        S[Browser extension<br/>views, likes, price changes]
    end
    P --> A
    F --> A
    A <--> N
    N --> V --> N
    N --> G --> N
    N --> C --> N
    N --> PR --> N
    A <--> CT
    CT --> N --> X
    S <--> A
    N -. errors .-> T[Telegram alerts]
```

## Contents

| | Chapter | What it covers |
|---|---|---|
| 1 | [Context and problem](docs/01-context.md) | The business, the manual chain, where time, errors and mental load came from |
| 2 | [Architecture and infrastructure](docs/02-architecture.md) | Principles, component map, every layer and why that tool, integration patterns, environments |
| 3 | [Data model](docs/03-data-model.md) | Tables and relations, field families on an item, rules that keep data clean |
| 4 | [Item lifecycle](docs/04-item-lifecycle.md) | The state machine of an item, who moves each step, designed ways back |
| 5 | [Operations running in parallel](docs/05-operations.md) | Every workflow and automation with its trigger, a day in the system, one item from box to sale |
| 6 | [Where AI is used, and where it is not](docs/06-ai.md) | Vision, image generation, text, pricing; prompt design; cost per item |
| 7 | [Reliability](docs/07-reliability.md) | Error paths, alerts, recovery, sandbox, rollback, known limits |
| 8 | [How I build it](docs/08-how-i-build.md) | Brief, Claude Code, review, verification on real data, the repository as memory |
| 9 | [Results and limits](docs/09-results-and-limits.md) | Numbers with their sources, what changed, what is not done yet |
| A | [Semantic labeller workflow](workflows/semantic-labeller) | A real n8n production workflow, 45 nodes, identifiers removed |
| B | [Pricing engine workflow](workflows/pricing-engine) | A real n8n production workflow, 17 nodes, identifiers removed |
| C | [`tools/sanitize_n8n.py`](tools/sanitize_n8n.py) | How the workflows were cleaned for publishing, and checked afterwards |

## Five design choices

1. **AI interprets, code and people decide.** The vision model returns tags from a closed list; texts are composed by code; prices are proposed by a deterministic classifier and approved by a person.
2. **Coordination through data, not through calls.** Each workflow reads the states it owns in Airtable and writes only its fields, so workflows run in parallel without depending on each other.
3. **Never overwrite a person.** Automated writers fill only empty fields; raw photos are never modified.
4. **Every failure leaves a trace.** Error branch, log row, item marked as failed, Telegram alert.
5. **Every AI call has a cost line.** Tokens per item are logged, so cost per item is measured.

## About this repository

The production repository, the Airtable base and the Control Tower code are private. What is here describes the system as it runs, and the two workflows are real production exports: ids, hosts and credentials are replaced with placeholders (`appID_1`, `tblID_2`, `host-1.example`), and some business rules are shortened. Notes inside the workflows are in Italian, the language I work in.
