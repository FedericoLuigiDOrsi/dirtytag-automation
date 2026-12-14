<picture>
  <source media="(prefers-color-scheme: light)" srcset="../../assets/chapter-B-light.svg">
  <img src="../../assets/chapter-B-dark.svg" alt="Appendix B: Pricing engine" width="100%">
</picture>

<sub>🏠 [Index](../../README.md) · Context: [5. Operations](../../docs/05-operations.md), [6. Where AI is used](../../docs/06-ai.md)</sub>

Production export of October 2026 ([`workflow.json`](workflow.json)), 17 nodes. Identifiers and credentials are replaced with placeholders and some business fields are removed. Since December 2026 a later version adds gradual markdowns (small, regular price cuts, each still a proposal); it is not in this export.

Runs every morning at 06:00 and proposes price changes. It never changes a price by itself.

## Flow

1. **Read** the items on sale and the listings still active on the marketplace.
2. **Classify** (`Build · Classify Payload`, `POST · /api/classify`): items are sent in batches to a small classifier service that decides, per item, whether to hold the price or propose a change. Timeout 30 seconds, 3 attempts, then the error path.
3. **Queue** (`Map · Decisions`, `Create · PRICING_QUEUE`): one proposal per item goes to a queue; items with no action are skipped. The item is marked as "proposed" so it is not proposed twice.
4. **Notify**: a Telegram message says that proposals are waiting. A person approves or rejects them in the internal dashboard.
5. **Errors**: a log row and a Telegram alert that says whether the failure happened before or during the writing of proposals, because a failure in the middle can leave a partial queue.

## Why it is built this way

Price is the decision with the most direct effect on money, so it stays with a person. The engine removes the work of looking at every item every day; the decision stays human.
