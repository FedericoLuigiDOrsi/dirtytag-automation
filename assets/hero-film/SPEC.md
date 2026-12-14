# Hero film: one t-shirt, from the box to the sale

Source of the animated banner at the top of the README. The scenes are drawn by
`assets/make_hero_film.py` with the helpers of the figures, animated with HyperFrames
and rendered to GIF. Do not edit `compositions/` or `index.html` by hand: change the script.

```text
GOAL:    in about 24 seconds a stranger follows one item through the system and sees who
         writes what: a person catalogues and approves, the AI reads the photos, code writes the text.
OUTPUT:  HyperFrames, 1200 x 500, rendered as GIF at 15 fps, infinite loop, 48 colours, under 1 MB
TIME:    9 scenes: 2.6 2.2 2.6 2.0 3.4 2.4 2.0 3.0 3.3 s = 23.5 s; no sound (GIF)
LOOK:    the figures of the repo, nothing else: ink ground #0D0D0D, dark nodes #1A1816 with #3A3530
         edges, paper #E8D9C0 for data (the item record, stores, photos), red #CC0000 for a person
         deciding and for what the current scene has just written; wires with arrow heads and
         uppercase mono labels on an ink mask; title block and state rail of the old banner.
OBJECTS: the garment as a tech-pack flat (outline and stitching, no fill); the hang tag with SKU;
         front and back photos; the item record DT-XX-0001 with the field families of chapter 3,
         each with its owner and a mark (red: a person, outlined: a model, solid: code);
         actor nodes on the right (catalogue form, Drive, photo services, R2, Control Tower,
         AI gateway, Compose_Vinted_Texts, Vinted export, browser extension, pricing engine,
         Airtable automation); the listing card; the SOLD stamp.
LAYOUT:  title block top left, fixed; caption and components top right; item panel x 56-292;
         record x 430-720; actors x 860-1144; state rail at y 456.
MOTION:  at every cut the old caption, panel and actors slide out (0-0.25 s) while the new ones
         slide in from the same side (caption 0.15 s, panel 0.2 s, actor nodes 0.45 s, wires 0.75 s);
         the record works like an accordion: the closing family's rows fade, the family lines slide
         to their new place and the paper grows or shrinks with them (0.05-0.45 s), the new rows
         fade in (0.4 s), the values are written at 1.0 s; the previous rail fades out over the new
         one while the red dot slides (0.45 s).
         Eases: power3.out to enter, power2.inOut to move, back.out for the tag and the stamp.
         Everything is fromTo, so the runtime can seek both ways. Frame 0 is a full poster.
SHOTS:
  1 RAW_WAITING    the tag drops on the shirt; a person types the identity fields      Catalogued once, tracked by SKU
  2 RAW_PROCESSED  front and back photos; Drive links them by SKU                       Photos matched to the SKU
  3 AI_GENERATED   edited photo beside the raw one; photo services hand over to R2      Edited and checked, raw kept
  4 LISTING_READY  a person approves the photos in the Control Tower                    A person approves the photos
  5 LISTING_READY  the vision frame moves from front to back; decade, style, aesthetic,
                   silhouette fly from the photo into the record; "grunge" is struck out
                   (not in the vocabulary) and drops                                     The AI reads the photos
  6 LISTING_READY  Compose_Vinted_Texts writes title and description                    The code writes the text
  7 LISTING_DONE   the listing card; the export sets published                          Listed on Vinted
  8 LISTING_DONE   views and likes rise; the engine proposes, a person approves         Prices are proposed, people decide
  9 SOLD           the stamp; logistics: to pack; the stage clears for the loop         Sold, next stop: packing
BANNED:  any claim, number or price that is not in the chapters; tag values outside the labeller's
         vocabulary (except the one shown as dropped); marketplace logos or account names;
         clip-art illustration; styles that are not the figures' own.
QA:      `npx hyperframes check` with lint, runtime and layout errors at 0; snapshots of frame 0 and
         the middle of every scene; the GIF under 5 MB; the still (scene 5 at 12.7 s) in hero-still.png.
```

The README shows the GIF inside `<picture>`, with a `prefers-reduced-motion` source that
serves `hero-still.png`, so the animation stops for people who ask for less motion.
