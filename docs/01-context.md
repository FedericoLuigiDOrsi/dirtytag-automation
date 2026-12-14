<img src="../assets/chapter-01.svg" alt="Chapter 1: Context and problem" width="100%">

<sub>🏠 [Index](../README.md) · → [2. Architecture](02-architecture.md)</sub>

## The business

DirtyTag resells vintage and second-hand clothing, mostly technical outerwear, Italian archive brands and sportswear. Stock is bought in lots, then every piece is checked, catalogued, photographed, listed, sold, packed and shipped one by one. Vinted is the main sales channel; Catawiki is reached through CSV export.

I run it alone. That is the constraint that shaped every design choice: a bottleneck here is not machine capacity, it is the attention of one person.

## The chain before the system

Every item went through the same manual chain, from the box to the customer.

```mermaid
flowchart TD
    subgraph Intake["Physical intake"]
        A[Unpack the lot] --> B[Quality check and defect triage]
        B --> C[Catalogue: form, SKU written by hand]
        C --> D[Group by category for the shoot]
        D --> E[Photograph front, back, labels, details]
    end
    subgraph Listing["Listing"]
        E --> F[Write title and description]
        F --> G[Decide a price]
        G --> H[Choose what to publish]
        H --> I[Export, import, fix fields by hand, publish]
    end
    subgraph After["After the sale"]
        I --> J[Answer buyers: measurements, discounts]
        J --> K[Record the sale and the fees]
        K --> L[Pack, label, ship]
        L --> M[Handle returns]
    end
    classDef default fill:#FBF7F0,stroke:#0D0D0D,color:#0D0D0D
    classDef focal fill:#CC0000,stroke:#CC0000,color:#FFFFFF
    class F,G focal
    style Intake fill:#F4ECDD,stroke:#E8D9C0,color:#0D0D0D
    style Listing fill:#F4ECDD,stroke:#E8D9C0,color:#0D0D0D
    style After fill:#F4ECDD,stroke:#E8D9C0,color:#0D0D0D
```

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
