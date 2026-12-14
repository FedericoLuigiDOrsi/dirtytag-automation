<img src="../assets/chapter-08.svg" alt="Chapter 8: How I build it" width="100%">

<sub>🏠 [Index](../README.md) · ← [7. Reliability](07-reliability.md) · → [9. Results and limits](09-results-and-limits.md)</sub>

I am a management engineer, not a software developer. I design the system, its data model and its rules; the code is written with **Claude Code**, under my direction.

## The loop

```mermaid
flowchart LR
    A[Friction observed<br/>in real operations] --> B[Brief<br/>goal, files allowed, out of scope, how to verify]
    B --> C[Claude Code writes<br/>on an isolated branch]
    C --> D[I review the diff]
    D --> E[Verify on real data<br/>test copy first, then live]
    E --> F[Record: decision, changelog,<br/>live contract updated]
    F --> A
    classDef default fill:#FBF7F0,stroke:#0D0D0D,color:#0D0D0D
    classDef focal fill:#CC0000,stroke:#CC0000,color:#FFFFFF
    class E focal
```

## Practices

- **The repository is the memory.** Every workflow has a contract (what it reads, what it writes, which states it touches), every decision has a record, every change has a changelog entry. A new session starts by reading them, not from my memory.
- **Verification is not optional.** "Done" means read back from the live system: the workflow in n8n, the rows in Airtable, the page in the browser. A report from an agent is a claim until it is checked.
- **Automated checks in CI.** Scripts check, for example, that a workflow's error branch is wired, or that the copy of the text composer inside a workflow is identical to the one in the app.
- **Small reversible steps.** A change is tried on a copy, published with a rollback ready, and only then extended.
- **Data fixes with a safety net.** Before a bulk fix: backup first, then the fix, then a final check that nothing outside the target changed. This is how 169 items with wrong measurement labels were fixed.

## Tools

Airtable, n8n, Vercel, Cloudflare R2, Google Drive, Telegram, GitHub, JavaScript and TypeScript, Python, and Claude Code for the code.
