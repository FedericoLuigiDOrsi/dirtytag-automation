#!/usr/bin/env python3
"""Draw the scenes of the hero film as SVG, with the helpers of the diagrams.

Usage: python3 assets/make_hero_film.py   # writes assets/hero-film/scenes/scene-*.svg and the film pages
Then: npx hyperframes render assets/hero-film --format gif --fps 15 -o /tmp/hero-raw.gif
      ffmpeg -i /tmp/hero-raw.gif -vf "split[a][b];[a]palettegen=max_colors=48[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" -loop 0 assets/hero.gif
      (48 colours and only the changed rectangle per frame: 13 MB down to under 1 MB)

Each SVG is the end state of one scene. The same SVG goes into a HyperFrames page
(assets/hero-film/compositions) with a GSAP timeline that brings in what the scene adds,
so drawing and motion come from one source and the film keeps the style of the figures.
The item record follows chapter 3: one family of fields per stage, each with its owner.
Tag values are real entries of the labeller's closed vocabulary (Appendix A).
"""
import re

from make_assets import svg, STATES
from make_diagrams import node, wire, label, text, esc, INK, RED, PAPER, WHITE, MUTED, SANS, MONO, CARD, EDGE, DARKSUB, OUT

W, H = 1200, 500
LINE, IDLE = "#CDBFA6", "#A89C86"  # rule between record rows; a family still empty
DEFS = "<defs>" + "".join(
    f'<marker id="{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
    f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for i, c in (("am", MUTED), ("ar", RED))) + "</defs>"
PX, PY, PW, PH = 56, 168, 236, 242      # item panel
RX, RY, RW = 430, 160, 290              # Airtable record
NX, NW = 860, 284                       # actor nodes

# family, owner, owner kind (person / model / code)
FAMILIES = [("Identity", "catalogue form", "person"), ("Photos", "photo pipeline", "code"),
            ("Semantic layer", "AI labeller", "model"), ("Listing texts", "text composer", "code"),
            ("Publication", "export", "code"), ("Pricing", "engine + a person", "person"),
            ("Logistics", "automations", "code")]

# caption, components, state, panel, family opened, {field: value}, actors
# actor = (name, sub, kind, wire label, red); a label starting with ^ hands over to the node below
SCENES = [
    ("Catalogued once, tracked by SKU", "Control Tower catalogue form", 0, "tag", "Identity",
     {"category": "T-shirt", "size on label": "L", "condition": "#46", "start price": "#38"},
     [("Catalogue form", "a person types", "focal", "identity, prices", True)]),
    ("Photos matched to the SKU", "Google Drive", 1, "shots", "Photos",
     {"raw front": "linked", "raw back": "linked"}, [("Google Drive", "raw photos", "store", "linked by SKU", False)]),
    ("Edited and checked, raw kept", "photo editing service · image model · R2", 2, "edited", "Photos",
     {"edited": "#90", "quality check": "pending"},
     [("Photo services", "editing, quality gate", "node", "^versions", False), ("Cloudflare R2", "edited images", "store", "photos on R2", False)]),
    ("A person approves the photos", "Control Tower", 3, "edited", "Photos",
     {"quality check": "approved"}, [("Control Tower", "a person approves", "focal", "approved", True)]),
    ("The AI reads the photos", "semantic labeller · n8n · Gemini vision", 3, "look", "Semantic layer",
     {"decade": "1990s", "style": "casual", "aesthetic": "90s streetwear", "silhouette": "boxy"},
     [("AI gateway", ("vision, closed", "vocabulary only"), "node", "tags", False)]),
    ("The code writes the text", "Compose_Vinted_Texts", 3, "edited", "Listing texts",
     {"title": "#150", "description": "#120"},
     [("Compose_Vinted_Texts", ("same input,", "same text"), "node", "title, text", False)]),
    ("Listed on Vinted", "Vinted export · R2", 4, "listing", "Publication",
     {"published": "yes", "listed date": "#60"}, [("Vinted export", "listing file", "node", "published", False)]),
    ("Prices are proposed, people decide", "browser extension · pricing engine · Control Tower", 4, "signals", "Pricing",
     {"proposal": "approved"},
     [("Browser extension", "views, likes", "node", "signals", False), ("Pricing engine", "daily 06:00", "node", "^proposal", False),
      ("Control Tower", "a person approves", "focal", "approved", True)]),
    ("Sold, next stop: packing", "Airtable automation", 5, "sold", "Logistics",
     {"logistics": "to pack"}, [("Airtable automation", "sale row created", "node", "sold", False)]),
]


DUR = [2.6, 2.2, 2.6, 2.0, 3.4, 2.4, 2.0, 3.0, 3.3]  # the last one holds SOLD for 2 s  # seconds per scene


def mono(x, y, t, size=12, color=MUTED, anchor="start", weight=400, spacing=0):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{anchor}"{ls}>{esc(t)}</text>')


def head(cap, comp):
    return (f'<rect width="{W}" height="{H}" rx="14" fill="{INK}"/>'
            + mono(56, 50, "SYSTEM WRITE-UP · DECEMBER 2026", 13, PAPER, spacing=3)
            + f'<text x="52" y="112" font-family="{SANS}" font-size="60" font-weight="900" fill="{RED}" letter-spacing="2">DIRTYTAG</text>'
            + text(56, 146, "An automated operating system for second-hand resale", 19, WHITE)
            + caption(cap, comp))


def caption(cap, comp, cls="cap"):
    return f'<g class="{cls}">' + text(1144, 96, cap, 26, WHITE, "end", weight=700) + mono(1144, 124, comp, 13, MUTED, "end") + "</g>"


def plain(svg_part):
    """A copy with no animation classes, for what leaves the screen at a cut."""
    return re.sub(r' (class|data-dx|data-dy)="[^"]*"', "", svg_part)


def rail_x(i):
    return 120 + i * (1080 - 120) / (len(STATES) - 1)


def rail(active, dot=True):
    x0, x1, ty = 120, 1080, 456
    step = (x1 - x0) / (len(STATES) - 1)
    out = [f'<line x1="{x0}" y1="{ty}" x2="{x1}" y2="{ty}" stroke="{MUTED}" stroke-width="2" stroke-dasharray="2 6"/>']
    for i, s in enumerate(STATES):
        cx, wch, on = x0 + i * step, 8.2 * len(s) + 24, i == active
        out.append(f'<rect x="{cx-wch/2:.1f}" y="{ty-15}" width="{wch:.1f}" height="30" rx="4" fill="{RED if on else INK}" stroke="{RED if on else MUTED}"/>'
                   + mono(round(cx, 1), ty + 5, s, 12, PAPER, "middle"))
    return "".join(out) + (f'<g class="dot"><circle cx="{x0 + active*step:.1f}" cy="{ty-30}" r="6" fill="{RED}"/></g>' if dot else "")


def sketch(x, y, s=1.0, color=PAPER):
    """The garment as a tech-pack flat: outline and stitching, no fill."""
    body = "M108,28 L58,44 L16,112 L60,130 L76,100 L76,288 L224,288 L224,100 L240,130 L284,112 L242,44 L192,28 Q150,66 108,28 Z"
    return (f'<g transform="translate({x},{y}) scale({s})" fill="none" stroke="{color}" stroke-linejoin="round">'
            f'<path d="{body}" stroke-width="{2/s:.2f}"/><path d="M108,28 Q150,66 192,28 M100,30 Q150,80 200,30" stroke-width="{1.5/s:.2f}"/>'
            f'<path d="M76,278 H224 M24,106 L64,122 M276,106 L236,122" stroke-width="{1/s:.2f}" stroke-dasharray="3 3"/>'
            f'<rect x="142" y="52" width="16" height="8" stroke-width="{1/s:.2f}"/></g>')


def frame(x, y, w, h, fill=CARD, stroke=EDGE):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'


def small_tag(x, y):
    return (f'<g class="tag"><line x1="{x+22}" y1="{y-26}" x2="{x+22}" y2="{y}" stroke="{PAPER}" stroke-width="1.5"/>'
            f'<path d="M{x+10},{y} H{x+34} L{x+44},{y+10} V{y+58} H{x} V{y+10} Z" fill="{PAPER}"/>'
            f'<circle cx="{x+22}" cy="{y+10}" r="3" fill="{INK}"/>' + mono(x + 22, y + 34, "SKU", 9, INK, "middle")
            + f'<rect x="{x+6}" y="{y+42}" width="32" height="8" fill="{RED}"/></g>')


def listing(stamp=False, signals=False):
    x, y, w, h = PX, PY, PW, PH
    out = [frame(x, y, w, h, PAPER, PAPER), f'<rect x="{x+14}" y="{y+14}" width="{w-28}" height="140" rx="4" fill="{INK}"/>',
           sketch(x + 66, y + 22, 0.42), mono(x + 14, y + 176, "VINTED", 11, DARKSUB, spacing=2),
           f'<rect x="{x+14}" y="{y+188}" width="150" height="9" fill="{INK}"/><rect x="{x+14}" y="{y+204}" width="96" height="9" fill="{INK}"/>']
    if signals:  # views and likes as rising bars: no figures
        for i, (word, bh) in enumerate((("views", 34), ("likes", 22))):
            bx = x + 176 + i * 26
            out.append(f'<rect class="bar" x="{bx}" y="{y+226-bh}" width="16" height="{bh}" fill="{INK}"/>' + mono(bx + 8, y + 236, word, 8, DARKSUB, "middle"))
    if stamp:
        cx, cy = x + w / 2, y + 90
        out.append(f'<g class="stamp"><g transform="rotate(-8 {cx} {cy})"><rect x="{cx-78}" y="{cy-30}" width="156" height="60" rx="4" fill="none" stroke="{RED}" stroke-width="5"/>'
                   f'<text x="{cx}" y="{cy+16}" font-family="{SANS}" font-size="44" font-weight="900" fill="{RED}" text-anchor="middle" letter-spacing="4">SOLD</text></g></g>')
    return "".join(out)


def panel(kind):
    x, y, w, h = PX, PY, PW, PH
    if kind == "tag":
        return frame(x, y, w, h) + sketch(x + 22, y + 22, 0.64) + small_tag(x + 150, y + 66) + mono(x + w / 2, y + h - 12, "on the table", 12, MUTED, "middle")
    if kind in ("shots", "look"):  # front and back; under "look" the vision model frames each one
        fill, ink, sub = (CARD, PAPER, MUTED) if kind == "shots" else (PAPER, INK, DARKSUB)
        out = "".join(frame(x + i * 124, y, 112, h, fill, EDGE if kind == "shots" else PAPER) + sketch(x + i * 124 + 8, y + 50, 0.32, ink)
                      + mono(x + i * 124 + 56, y + h - 12, role, 12, sub, "middle") for i, role in enumerate(("front", "back")))
        if kind == "look":
            out += (f'<g class="vf"><rect x="{x+6}" y="{y+44}" width="100" height="112" fill="none" stroke="{RED}" stroke-width="2" stroke-dasharray="6 4"/>'
                    + mono(x + 8, y + 36, "vision reads", 11, RED) + "</g>")
        return out
    if kind == "edited":
        return (frame(x, y, w, h, PAPER, PAPER) + sketch(x + 22, y + 18, 0.64, INK) + mono(x + w - 12, y + h - 12, "edited", 12, DARKSUB, "end")
                + frame(x + 8, y + h - 66, 58, 58) + sketch(x + 12, y + h - 62, 0.17) + mono(x + 74, y + h - 12, "raw", 12, DARKSUB))
    return listing(stamp=kind == "sold", signals=kind in ("signals", "sold"))


def owner_mark(x, y, kind):
    """Who writes a family: a person (red), a model (outlined), code (solid ink)."""
    fill, stroke = {"person": (RED, RED), "model": (PAPER, INK), "code": (INK, INK)}[kind]
    return f'<rect x="{x}" y="{y}" width="9" height="9" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'


def fields_at(j):
    vals = {}
    for sc in SCENES[: j + 1]:
        vals.setdefault(sc[4], {}).update(sc[5])
    return vals


def layout(j):
    """The y of every family line and of the open family's rows in scene j, and the record height."""
    fams, rows, y = {}, {}, RY + 34
    for fam, *_ in FAMILIES:
        fams[fam], y = y, y + 20
        if fam == SCENES[j][4]:
            for k in fields_at(j)[fam]:
                rows[k], y = y, y + 18
    return fams, rows, y + 4 - RY


def field_row(k, v, y, hot):
    val = (f'<rect x="{RX+132}" y="{y+4}" width="{int(v[1:])}" height="9" fill="{RED if hot else INK}"/>' if v.startswith("#")
           else mono(RX + 132, y + 12, v, 11, RED if hot else INK, weight=700 if hot else 400))
    if hot:  # dx, dy: from the front photo to this value, for the tags that fly in
        val = f'<g class="f" data-dx="{PX + 20 - (RX + 132)}" data-dy="{PY + 100 - y}">{val}</g>'
    return mono(RX + 30, y + 12, k, 11, DARKSUB) + val


def record(i, film=False):
    """The item row: every family with its owner; the family of this scene is open, its new values in red.
    In the film the families slide from where they were in the previous scene, like an accordion."""
    vals, filled = fields_at(i), {sc[4] for sc in SCENES[: i + 1]}
    opened, new = SCENES[i][4], set(SCENES[i][5])
    fams, rows, h = layout(i)
    moving = film and i > 0
    p_fams, p_rows, p_h = layout(i - 1) if moving else (fams, rows, h)
    p_opened = SCENES[i - 1][4]
    out = [f'<rect class="rbg" x="{RX}" y="{RY}" width="{RW}" height="{h}" rx="6" fill="{PAPER}"/>',
           mono(RX + 14, RY + 23, "DT-XX-0001", 15, INK, weight=700),
           '<g class="st">' + mono(RX + RW - 14, RY + 23, STATES[SCENES[i][2]], 11, RED, "end", weight=700) + "</g>"]
    if moving and opened != p_opened:  # the family that closes: its rows fade where they were
        pnew = set(SCENES[i - 1][5])
        out.append('<g class="closing">' + plain("".join(field_row(k, v, p_rows[k], k in pnew)
                                                          for k, v in fields_at(i - 1)[p_opened].items())) + "</g>")
    for fam, owner, kind in FAMILIES:
        y, on = fams[fam], fam in filled
        out.append(f'<g class="fam" data-dy="{p_fams[fam] - y}"><line x1="{RX}" y1="{y}" x2="{RX+RW}" y2="{y}" stroke="{LINE}"/>'
                   + owner_mark(RX + 14, y + 6, kind)
                   + f'<text x="{RX+30}" y="{y+14}" font-family="{SANS}" font-size="12" font-weight="700" fill="{INK if on else IDLE}">{esc(fam)}</text>'
                   + mono(RX + RW - 14, y + 14, owner, 10, DARKSUB if on else IDLE, "end") + "</g>")
        if fam != opened:
            continue
        for k, v in vals[fam].items():
            row = field_row(k, v, rows[k], k in new)
            fresh = moving and (opened != p_opened or k not in p_rows)  # a row that was not open before
            out.append(f'<g class="row">{row}</g>' if fresh else row)
    return "".join(out)


def actors(items):
    n, hgt = len(items), 64 if len(items) < 3 else 58
    gap = (232 - n * hgt) / (n - 1) if n > 1 else 0
    top = RY if n > 1 else RY + 84
    out = []
    for i, (name, sub, kind, lab, red) in enumerate(items):
        y = round(top + i * (hgt + gap))
        out.append(f'<g class="n">{node(NX, y, NW, hgt, name, sub, kind)}</g>')
        if lab.startswith("^"):  # hands over to the node below, not to the record
            nxt = round(top + (i + 1) * (hgt + gap))
            out.append('<g class="w">' + wire([(NX + NW // 2, y + hgt), (NX + NW // 2, nxt)]) + label(NX + NW // 2 + 10, (y + hgt + nxt) // 2 + 6, lab[1:], "start") + "</g>")
        elif lab:
            ly = y + hgt // 2
            out.append('<g class="w">' + wire([(NX, ly), (RX + RW, ly)], red=red) + label((NX + RX + RW) / 2, ly - 8, lab, color=WHITE if red else None) + "</g>")
    return "".join(out)


def base(kind):
    return "listing" if kind in ("listing", "signals", "sold") else kind


def extra(kind):
    if kind != "look":
        return ""
    # a tag outside the vocabulary is dropped, never saved
    return (f'<g class="x"><rect x="{NX-110}" y="{RY+150}" width="96" height="20" rx="3" fill="{INK}" stroke="{MUTED}" stroke-dasharray="3 3"/>'
            + mono(NX - 62, RY + 164, "grunge", 11, MUTED, "middle")
            + f'<line x1="{NX-104}" y1="{RY+160}" x2="{NX-20}" y2="{RY+160}" stroke="{RED}" stroke-width="1.5"/>'
            + mono(NX - 62, RY + 186, "not in the list", 10, MUTED, "middle") + "</g>")


def scene(i, film=False):
    """The end state of scene i. In the film it also carries what the previous scene leaves behind
    (caption, panel, actors, rail), drawn plain, to slide out while the new parts come in."""
    cap, comp, state, kind, _fam, _vals, acts = SCENES[i]
    prev, cut_in = SCENES[i - 1], film and i > 0
    new_panel = cut_in and base(kind) != base(prev[3])  # frame 0 is the poster: nothing hidden
    stage = []
    if new_panel:
        stage.append(f'<g class="out-p">{plain(panel(prev[3]))}</g>')
    stage += [f'<g class="{"p in" if new_panel else "p"}">{panel(kind)}</g>', wire([(PX + PW, RY + 116), (RX, RY + 116)]),
              record(i, film)]
    if cut_in:
        stage.append(f'<g class="out-a">{plain(actors(prev[6]) + extra(prev[3]))}</g>')
    stage += [actors(acts), extra(kind)]
    was = f'<g class="was" data-layout-allow-overlap>{rail(prev[2], dot=False)}</g>' if cut_in and prev[2] != state else ""
    out_cap = caption(prev[0], prev[1], "out-cap") if cut_in else ""
    body = [DEFS, head(cap, comp), out_cap, '<g class="stage">', *stage, "</g>", rail(state), was]
    out = svg(W, H, "".join(body), f"Hero film scene {i+1}", f"Scene {i+1} of the hero film: {cap}.")
    return out.replace('id="am"', f'id="am{i}"').replace("url(#am)", f"url(#am{i})").replace('id="ar"', f'id="ar{i}"').replace("url(#ar)", f"url(#ar{i})")


def timeline(i):
    """GSAP for scene i: everything fromTo, so the runtime can seek in both directions.
    0-0.25 s the old parts slide out, 0.05-0.45 s the record folds, then the new parts come in."""
    kind, state, prev = SCENES[i][3], SCENES[i][2], SCENES[i - 1][2]
    look = kind == "look"
    t0 = 1.35 if look else 1.0  # when the record values are written
    steps = [] if i == 0 else [
        '".out-cap", {opacity: 1, x: 0}, {opacity: 0, x: -12, duration: 0.2, ease: "power2.in"}, 0',
        '".cap", {opacity: 0, x: 16}, {opacity: 1, x: 0, duration: 0.3, ease: "power3.out"}, 0.15',
        '".out-p", {opacity: 1, x: 0}, {opacity: 0, x: -24, duration: 0.25, ease: "power2.in"}, 0',
        '".p.in", {opacity: 0, x: 24}, {opacity: 1, x: 0, duration: 0.35, ease: "power3.out"}, 0.2',
        '".out-a", {opacity: 1, x: 0}, {opacity: 0, x: 40, duration: 0.25, ease: "power2.in"}, 0',
        '".closing", {opacity: 1}, {opacity: 0, duration: 0.15, ease: "none"}, 0',
        '".fam", {y: (k, el) => +el.dataset.dy}, {y: 0, duration: 0.4, ease: "power2.inOut"}, 0.05',
        f'".rbg", {{attr: {{height: {layout(i - 1)[2]}}}}}, {{attr: {{height: {layout(i)[2]}}}, duration: 0.4, ease: "power2.inOut"}}, 0.05',
        '".row", {opacity: 0}, {opacity: 1, duration: 0.25, ease: "none", stagger: 0.06}, 0.4',
    ]
    steps += [
        '".tag", {opacity: 0, y: -60}, {opacity: 1, y: 0, duration: 0.55, ease: "back.out(1.6)"}, 0.2',
        '".n", {opacity: 0, x: 30}, {opacity: 1, x: 0, duration: 0.35, ease: "power3.out", stagger: 0.2}, 0.45',
        '".w", {opacity: 0, x: 12}, {opacity: 1, x: 0, duration: 0.3, ease: "power2.out", stagger: 0.2}, 0.75',
        '".st", {opacity: 0}, {opacity: 1, duration: 0.2, ease: "none"}, 0.5',
        '".bar", {scaleY: 0}, {scaleY: 1, duration: 0.5, ease: "power2.out", stagger: 0.2, transformOrigin: "50% 100%"}, 0.35',
        '".stamp", {opacity: 0, scale: 1.5}, {opacity: 1, scale: 1, duration: 0.2, ease: "back.out(2)", transformOrigin: "50% 50%"}, 1.0',
    ]
    if look:  # the frame moves from the front photo to the back, then the tags fly into the record
        steps += ['".vf", {opacity: 0}, {opacity: 1, duration: 0.2, ease: "none"}, 0.3',
                  '".vf", {x: 0}, {x: 124, duration: 0.5, ease: "power2.inOut", immediateRender: false}, 0.75',
                  '".f", {opacity: 0, x: (k, el) => +el.dataset.dx, y: (k, el) => +el.dataset.dy}, '
                  f'{{opacity: 1, x: 0, y: 0, duration: 0.45, ease: "power2.inOut", stagger: 0.3}}, {t0}',
                  '".x", {opacity: 0}, {opacity: 1, duration: 0.2, ease: "none"}, 1.65',
                  '".x", {opacity: 1, y: 0}, {opacity: 0.35, y: 18, duration: 0.4, ease: "power2.in", immediateRender: false}, 2.6']
    else:
        steps.append(f'".f", {{opacity: 0, x: -8}}, {{opacity: 1, x: 0, duration: 0.25, ease: "power2.out", stagger: 0.22}}, {t0}')
    if i and state != prev:
        steps += ['".was", {opacity: 1}, {opacity: 0, duration: 0.25, ease: "power2.in"}, 0.15',
                  f'".dot", {{x: {rail_x(prev) - rail_x(state):.1f}}}, {{x: 0, duration: 0.45, ease: "power2.inOut"}}, 0.05']
    if i == len(SCENES) - 1:  # clear the stage before the loop starts again
        steps.append(f'".stage", {{opacity: 1}}, {{opacity: 0, duration: 0.3, ease: "power2.in", immediateRender: false}}, {DUR[i] - 0.35:.2f}')
    sid = f"s{i+1}"
    lines = "\n".join(f'    if (q(' + s.split(",", 1)[0] + ').length) tl.fromTo(q(' + s.split(",", 1)[0] + '),' + s.split(",", 1)[1] + ');' for s in steps)
    return (f'  <script>\n    const tl = gsap.timeline({{ paused: true }});\n'
            f'    const q = (s) => document.querySelectorAll("#{sid} " + s);\n{lines}\n'
            f'    window.__timelines["{sid}"] = tl;\n  </script>')


def page(i):
    sid = f"s{i+1}"
    body = scene(i, film=True).replace('<svg xmlns', '<svg style="position:absolute;inset:0;width:100%;height:100%" xmlns', 1)
    return (f'<template>\n  <style>\n    #{sid} {{ position: absolute; inset: 0; }}\n  </style>\n'
            f'  <div id="{sid}" data-composition-id="{sid}" data-width="{W}" data-height="{H}">\n{body}  </div>\n'
            f'{timeline(i)}\n</template>\n')


def index():
    hosts, start = [], 0.0
    for i, d in enumerate(DUR):
        hosts.append(f'      <div id="s{i+1}" data-composition-id="s{i+1}" data-composition-src="compositions/s{i+1}.html" '
                     f'data-start="{start:.1f}" data-duration="{d}" data-track-index="1" data-track-kind="graphics" '
                     f'data-width="{W}" data-height="{H}"></div>')
        start += d
    return ('<!DOCTYPE html>\n<html lang="en">\n  <head>\n    <meta charset="UTF-8" />\n'
            f'    <meta name="viewport" content="width={W}, height={H}" />\n'
            '    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>\n'
            '    <style>html, body { margin: 0; background: #0D0D0D; }</style>\n  </head>\n  <body>\n'
            f'    <div id="root" data-composition-id="main" data-start="0" data-duration="{start:.1f}" data-width="{W}" data-height="{H}">\n'
            + "\n".join(hosts) + '\n    </div>\n    <script>\n      window.__timelines["main"] = gsap.timeline({ paused: true });\n'
            '    </script>\n  </body>\n</html>\n')


if __name__ == "__main__":
    dest = OUT / "hero-film" / "scenes"
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob("scene-*.svg"):
        old.unlink()
    pages = OUT / "hero-film" / "compositions"
    pages.mkdir(exist_ok=True)
    for i in range(len(SCENES)):
        (dest / f"scene-{i+1}.svg").write_text(scene(i), encoding="utf-8")
        (pages / f"s{i+1}.html").write_text(page(i), encoding="utf-8")
    (OUT / "hero-film" / "index.html").write_text(index(), encoding="utf-8")
    assert len(DUR) == len(SCENES) and len(list(dest.glob("scene-*.svg"))) == len(SCENES)  # ponytail: smoke check only
    print(f"{len(SCENES)} scenes and film pages written to {OUT / 'hero-film'}")
