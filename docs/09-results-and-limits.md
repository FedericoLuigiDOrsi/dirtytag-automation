<picture>
  <source media="(prefers-color-scheme: light)" srcset="../assets/chapter-09-light.svg">
  <img src="../assets/chapter-09-dark.svg" alt="Chapter 9: Results and limits" width="100%">
</picture>

<sub>🏠 [Index](../README.md) · ← [8. How I build it](08-how-i-build.md)</sub>

> [!IMPORTANT]
> Every number here has a source. Where the source is an estimate, it says so.

## Results

| Result | Source | How to read it |
|---|---|---|
| Manual desk work per item from **15-25 minutes to about 90 seconds** | Academic thesis on DirtyTag, period December 2025 to May 2026 | Estimate with indicative values; photography excluded |
| About **EUR 0.90 of AI cost per item** | Same thesis | Estimate |
| **2,546 items** tracked in the system | Airtable, read on 24 October 2026 | A count at that date |
| **2,545 items read**, **550 listing texts** found with wrong measurement labels, **169 items fixed** | Change log of the data-quality run, 30 September 2026 | The other wrong texts were not fixed in that run |
| New pricing engine compared with the previous one in a **backtest on real data: 49 items, 343 decisions** | Same thesis | It measures how much the proposals diverge, not realised margin |

## What changed for the operator

- Matching photos to items, writing listing texts and preparing export files no longer take manual work per item.
- Prices are proposed every morning; the decision takes a tap per item instead of a review of the whole stock.
- Failures arrive as a Telegram message with the item and the step, instead of being discovered days later.

## Limits

- **The system evolved, and parts were retired.** The first pipeline (a unified processor and an image generator chained by triggers) is no longer running; its contracts remain in the private repository as history. Photo generation moved to on-demand orders from the review app.
- **Some pieces are not proven at volume.** Measurement from photos is a prototype; the new photo-to-listing flow runs on the sandbox base.
- **Documentation drifts.** I track the divergences between the repository and the live system explicitly, but the tracking itself has to be kept up.
- **One person.** The design reduces the load on one operator; it has not yet been tested with a team, although the review app already has roles per team member.

## What this repository leaves out

The production repository, the Airtable base, the review app code and the private services. The two workflows in the appendix are real production exports with identifiers removed and some business rules shortened.
