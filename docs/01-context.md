<picture>
  <source media="(prefers-color-scheme: light)" srcset="../assets/chapter-01-light.svg">
  <img src="../assets/chapter-01-dark.svg" alt="Chapter 1: Context and problem" width="100%">
</picture>

<sub>🏠 [Index](../README.md) · → [2. Architecture](02-architecture.md)</sub>

## The business

DirtyTag resells vintage and second-hand clothing, mostly technical outerwear, Italian archive brands and sportswear. Stock is bought in lots, then every piece is checked, catalogued, photographed, listed, sold, packed and shipped one by one. Vinted is the main sales channel; Catawiki is reached through CSV export.

I run it alone. That is the constraint that shaped every design choice: a bottleneck here is not machine capacity, it is the attention of one person.

## The chain before the system

Every item went through the same manual chain, from the box to the customer.

<img src="../assets/fig-1-manual-chain.svg" alt="Thirteen manual steps in three phases (physical intake, listing, after the sale), each tagged with the pain it caused: time, errors or mental load." width="100%">

## Where the time went

Before building anything I mapped the real process with a structured interview: one step at a time, what goes in, what comes out, how long, how often, what hurts. The process document wins over the technical documentation when they disagree, because the repository describes the system as built and the interview describes the system as used.

The map showed three kinds of pain, and they need different answers:

| Kind | Example | What helps |
|---|---|---|
| **Time** | writing texts, matching photos to items, preparing exports | automation |
| **Errors** | SKUs written by hand that collide, measurements missing, fields to fix after every import | rules and checks in the data model |
| **Mental load** | deciding prices item by item, choosing what to publish, remembering what is stuck | queues and proposals that a person approves in seconds |

The goal I set was not "automate everything". It was: remove the typing, keep the decisions with a person, and make every decision fast.

## What this repository describes

The chapters that follow describe the system as it runs in December 2026: the infrastructure, the data model, the life of an item, the operations that run in parallel, where AI is used and where it is deliberately not used, how failures are handled, and how I build and verify it.
