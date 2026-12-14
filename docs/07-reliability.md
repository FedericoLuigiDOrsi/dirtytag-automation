<img src="../assets/chapter-07.svg" alt="Chapter 7: Reliability" width="100%">

<sub>🏠 [Index](../README.md) · ← [6. Where AI is used](06-ai.md) · → [8. How I build it](08-how-i-build.md)</sub>

A system run by one person must tell that person when something is wrong, with enough context to act, and must never leave data half written.

## The error path

```mermaid
flowchart LR
    S[Any step that can fail] -->|error output| B[Build error log<br/>workflow, node, SKU, detail]
    B --> L[(LOG_PIPELINE row)]
    B --> R[Mark the item as failed<br/>reset its trigger]
    B --> T[Telegram alert]
    R --> N[Continue with the next item]
    classDef default fill:#FBF7F0,stroke:#0D0D0D,color:#0D0D0D
    classDef focal fill:#CC0000,stroke:#CC0000,color:#FFFFFF
    class R focal
```

## Rules

| Rule | Why |
|---|---|
| Every node that can fail has an error output, and the run moves on to the next item | One bad item must not block a batch |
| A failed item is marked as failed and its trigger is reset | No item stuck in "processing" forever, no item retried in a loop |
| An item stuck in "processing" for too long becomes a candidate again | An interrupted run recovers by itself |
| External calls have a timeout and a fixed number of retries | A slow service fails fast and visibly |
| Alerts are deduplicated and say whether the failure happened before or during writes | Writes interrupted halfway need a different check than a failure before writing |
| A monitor watches the workers, the queues and the health of the photo service | Silence is also a failure: a queue that stops moving raises an alert |
| A daily check that the Google Drive credential still answers | Expired credentials fail quietly otherwise |
| A sandbox base and inactive test copies of workflows | Changes are tried on test data before production |
| A rollback file for every published workflow change | Going back is a known step, not an improvisation |

## Knowing what really runs

The repository and the live n8n instance can drift: a workflow edited in the editor, a name that no longer matches its content. I keep a page that lists what is live, read from n8n itself with the date of the reading, and a section that lists every divergence between the repository and the live system. A workflow is identified by its id, not its name.

## Known limits

> [!WARNING]
> Writing these down is part of reliability.

- The photo editing service runs on a local machine reached over a private network, as a temporary choice: on the server the background-removal library leaked memory.
- The measurement-from-photo service is still a prototype.
- The pricing engine proposes and records, but the final check that the price changed on the marketplace is still done by eye on samples.
