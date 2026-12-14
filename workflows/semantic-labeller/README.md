<picture>
  <source media="(prefers-color-scheme: light)" srcset="../../assets/chapter-A-light.svg">
  <img src="../../assets/chapter-A-dark.svg" alt="Appendix A: Semantic labeller" width="100%">
</picture>

<sub>🏠 [Index](../../README.md) · Context: [5. Operations](../../docs/05-operations.md), [6. Where AI is used](../../docs/06-ai.md)</sub>

Production export of 17 November 2026 ([`workflow.json`](workflow.json)), 45 nodes. Identifiers and credentials are replaced with placeholders; the brand-by-brand cluster guide in the prompt and some business rules are shortened in this public copy.

Runs every 5 minutes on 5 items at a time, and only on items that were never labelled.

## Flow

1. **Gate** (`Build_Formula`, `Search_INVENTARIO`): picks items with an empty semantic profile, a front photo and the right state. An item stuck in "processing" for more than 30 minutes becomes a candidate again, so an interrupted run recovers by itself.
2. **Size check** (`Build_Size_Key`, `Lookup_SIZE_GUIDE`, `IF_Size_OK`): the size on the label is matched against a size guide. If it cannot be matched, the item goes to a review state instead of getting a wrong size.
3. **Vision** (`Build_Step1_Prompt`, `Call_Step1_APIyi`, `Parse_Step1_Response`): front and back photos plus the item data go to a vision model. The answer is JSON; every tag is checked against a fixed vocabulary and anything outside it is dropped.
4. **Listing text** (`Compose_Vinted_Texts`): title and description are composed by deterministic code, the same code the internal dashboard uses. The model does not write the text. If a required fact is missing, nothing is written.
5. **Write** (`Write_Only_If_Empty`, `Update_INVENTARIO`): a field is written only if it is empty on the record.
6. **Cost and cleanup** (`Log_Cost_Vision`, `R2_Cleanup_Keys`): tokens per item go to a cost table, and the temporary photo copies are deleted.
7. **Errors**: the nodes that can fail have an error output that logs the error, marks the item as failed and moves on to the next one.

## Why it is built this way

The first versions let the model write the listing text as well. Now the model only interprets the photos, inside a closed vocabulary, and the text comes from code I can test: the same item always gets the same text, and a missing fact stops the write instead of being filled in.
