<img src="../assets/chapter-03.svg" alt="Chapter 3: Data model" width="100%">

<sub>🏠 [Index](../README.md) · ← [2. Architecture](02-architecture.md) · → [4. Item lifecycle](04-item-lifecycle.md)</sub>

The base is in Italian, the language the business runs in, so table names are Italian. The SKU (`DT-XX-NNNN`, where `XX` is the category) is the universal key: Drive folders, photo files, listing files and sales rows are all matched on it.

## Main tables

```mermaid
erDiagram
    INVENTARIO ||--o{ CONTABILITA : "sold or returned in"
    INVENTARIO ||--o{ PRICING_QUEUE : "gets price proposals"
    INVENTARIO ||--o{ VINTED_WARDROBE : "is listed as"
    INVENTARIO ||--o{ EXPORT_JOBS : "is exported by"
    INVENTARIO }o--|| SUBCATEGORY_MASTER : "belongs to"
    INVENTARIO }o--o| SIZE_GUIDE : "size normalised by"
    INVENTARIO }o--o| BRAND_TIER : "brand ranked by"
    CATALOGO }o--|| SUBCATEGORY_MASTER : "belongs to"
    VINTED_BATCHES ||--o{ VINTED_IMAGE_JOBS : "contains"
    VINTED_IMAGE_JOBS }o--|| INVENTARIO : "photos for"
    LOG_PIPELINE }o--o| INVENTARIO : "errors about"

    INVENTARIO {
        string SKU PK
        string Product_Status
        string Brand
        string Category
        string Condition
        number Start_price
        number Floor_price
        string Semantic_Profile
        string Pricing_State
        string Logistics_Status
    }
    CATALOGO {
        string SKU PK
        string Draft_Status
        string Photo_URLs
        string Export_Status
    }
    CONTABILITA {
        string Sold_SKU
        string Reason
        boolean Reversal
        string Kanban
    }
    PRICING_QUEUE {
        string SKU
        string Proposed_Action
        number Current_Price
        number Proposed_Price
        string Demand_State
    }
    VINTED_WARDROBE {
        string SKU
        string Listing_Status
    }
    EXPORT_JOBS {
        string Job_id
        string Status
        string Manifest
    }
    LOG_PIPELINE {
        string Pipeline
        string Error_Detail
        string Status
    }
```

| Table | What one row is | Written by |
|---|---|---|
| `INVENTARIO` | One physical item, its data, photos, texts, state and price history | Control Tower, workflows, Airtable automations |
| `CATALOGO` | An item photographed with the new photo-to-listing pipeline: a draft from the iPhone app, confirmed by a person. It is the home of new items, separate from the historical `INVENTARIO`; its export is still being built | iPhone app via n8n, Control Tower |
| `CONTABILITÀ` | A sale, a return or another ledger entry, with fees computed by formula | Control Tower sale form |
| `PRICING_QUEUE` | One price proposal waiting for a person | Pricing engine ([Appendix B](../workflows/pricing-engine)) |
| `VINTED_WARDROBE` | One listing as it is online now, with its last views and likes | Browser extension |
| `EXPORT_JOBS` | One asynchronous export request and its outcome | Export workflows |
| `VINTED_BATCHES`, `VINTED_IMAGE_JOBS` | An order of generated photos and its single jobs | Photo workflows |
| `LOG_PIPELINE` | One error or alert, with the workflow, the item and the detail | Every workflow's error branch |
| `SIZE_GUIDE`, `SUBCATEGORY_MASTER`, `BRAND_TIER` | Reference data: size conversion, marketplace categories, brand ranking | Me, by hand |
| `TEAM` | Who can use the Control Tower and with which role | Me, by hand |

## Field families on an item

An item row is wide because each stage of the life cycle owns a family of fields:

| Family | Examples | Owner |
|---|---|---|
| Identity | SKU, brand, category, sub-category, size on the label, condition | Catalogue form |
| Photos | raw photo list and ids, front and back ids, edited versions | Photo pipeline |
| Semantic layer | style, aesthetic, design and silhouette tags, decade, cluster, semantic profile | Semantic labeller |
| Listing texts | title and description per marketplace | Text composer |
| Publication | published flags per marketplace, listed date | Export confirmation |
| Pricing | start price, floor price, tier, pricing state, last action | Pricing engine, operator |
| Logistics | logistics status, return status | Airtable automations |
| Triggers | flags that wake a workflow | App and workflows, always reset after use |

## Rules that keep the data clean

- **Filters are formulas on exact values.** Renaming a state silently breaks every workflow that filters on it (no error, zero records found). States are a closed list and changes go through a review of every reader.
- **Triggers are reset by whoever consumes them**, on success and on failure. A trigger left on means a record processed forever or never.
- **Write only if empty.** Automated writers never overwrite a value a person entered.
- **Protected fields.** Data-quality fixes run with a backup first and a final check that no protected field changed.
