#!/usr/bin/env python3
"""Draw the diagrams of the write-up as self-hosted SVG, in the style of the banner.

Usage: python3 assets/make_diagrams.py   # writes assets/fig-*.svg

Layouts are placed by hand (no auto layout): connectors are orthogonal, each on
its own attach point, labels sit on an opaque mask beside their line.
"""
from make_assets import INK, RED, PAPER, WHITE, MUTED, SANS, MONO, OUT, svg

CARD, EDGE, ZONE, SUBRED, DARKSUB = "#1A1816", "#3A3530", "#2E2A26", "#FFD6D6", "#5A5248"
W = 1200
KINDS = {  # fill, stroke, name colour, sub colour
    "node": (CARD, EDGE, WHITE, MUTED), "focal": (RED, RED, WHITE, SUBRED),
    "store": (PAPER, PAPER, INK, DARKSUB), "ghost": (INK, MUTED, WHITE, MUTED),
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fits(text, size, mono, room):
    # ponytail: average glyph width, not real metrics; generous enough to catch overflow
    width = len(text) * size * (0.6 if mono else 0.55)
    assert width <= room, f"text too wide ({width:.0f} > {room}): {text}"


def node(x, y, w, h, name, sub=(), kind="node", left=False):
    fill, stroke, nc, sc = KINDS[kind]
    sub = [sub] if isinstance(sub, str) else list(sub)
    dash = ' stroke-dasharray="5 4"' if kind == "ghost" else ""
    base = y + h / 2 - (17 + 17 * len(sub)) / 2 + 14
    tx, anchor = (x + 18, "start") if left else (x + w / 2, "middle")
    fits(name, 17, False, w - 24)
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{dash}/>',
           f'<text x="{tx}" y="{base:.1f}" font-family="{SANS}" font-size="17" font-weight="600" fill="{nc}" text-anchor="{anchor}">{esc(name)}</text>']
    for i, s in enumerate(sub):
        fits(s, 13, True, w - 24)
        out.append(f'<text x="{tx}" y="{base + 19 + 17*i:.1f}" font-family="{MONO}" font-size="13" fill="{sc}" text-anchor="{anchor}">{esc(s)}</text>')
    return "".join(out)


def zone(x, y, w, h, label):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="{ZONE}" stroke-width="1.5" stroke-dasharray="4 4"/>'
            f'<text x="{x+14}" y="{y+20}" font-family="{MONO}" font-size="12" fill="{PAPER}" letter-spacing="2">{esc(label)}</text>')


def wire(pts, red=False, dashed=False, start=False, end=True, r=8, hop=None):
    """Orthogonal polyline with rounded corners; hop=(x, y) draws a bridge over a crossing."""
    d = f"M{pts[0][0]},{pts[0][1]}"
    for (x0, y0), (x1, y1), (x2, y2) in zip(pts, pts[1:], pts[2:]):
        sx, sy = (x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0)
        tx, ty = (x2 > x1) - (x2 < x1), (y2 > y1) - (y2 < y1)
        d += f" L{x1 - sx*r},{y1 - sy*r} Q{x1},{y1} {x1 + tx*r},{y1 + ty*r}"
    if hop:
        hx, hy = hop
        sgn = 1 if pts[-1][0] > hx else -1
        d += f" L{hx - sgn*7},{hy} A7,7 0 0 {1 if sgn > 0 else 0} {hx + sgn*7},{hy}"
    d += f" L{pts[-1][0]},{pts[-1][1]}"
    m = "ar" if red else "am"
    attrs = (f' marker-end="url(#{m})"' if end else "") + (f' marker-start="url(#{m})"' if start else "")
    dash = ' stroke-dasharray="5 4"' if dashed else ""
    return f'<path d="{d}" fill="none" stroke="{RED if red else MUTED}" stroke-width="{2 if red else 1.5}"{dash}{attrs}/>'


def label(x, y, text, anchor="middle", color=None, size=12):
    t = text.upper()
    w = len(t) * size * 0.6 + 12
    x0 = {"middle": x - w / 2, "start": x - 6, "end": x - w + 6}[anchor]
    # the mask's bottom edge sits on y: call with y = line - 8 for a gap of 8
    return (f'<rect x="{x0:.1f}" y="{y - size - 3}" width="{w:.1f}" height="{size + 3}" fill="{INK}"/>'
            f'<text x="{x}" y="{y - 3}" font-family="{MONO}" font-size="{size}" fill="{color or MUTED}" text-anchor="{anchor}">{esc(t)}</text>')


def text(x, y, t, size=14, color=WHITE, anchor="start", mono=False, weight=400):
    return (f'<text x="{x}" y="{y}" font-family="{MONO if mono else SANS}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{esc(t)}</text>')


def legend(y, items):
    out, x = [], 40
    for kind, t in items:
        fill, stroke = KINDS[kind][:2] if kind in KINDS else (INK, MUTED)
        dash = ' stroke-dasharray="3 3"' if kind == "ghost" else ""
        out.append(f'<rect x="{x}" y="{y-12}" width="16" height="16" rx="3" fill="{fill}" stroke="{stroke}"{dash}/>'
                   + text(x + 26, y + 1, t, 13, MUTED, mono=True))
        x += 26 + len(t) * 7.8 + 36
    return "".join(out)


DEFS = (f'<defs><marker id="am" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{MUTED}"/></marker>'
        f'<marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{RED}"/></marker></defs>')


def figure(h, eyebrow, parts, title, desc, style=""):
    body = (DEFS + f'<rect width="{W}" height="{h}" rx="14" fill="{INK}"/>'
            + text(40, 46, eyebrow, 13, PAPER, mono=True).replace("<text ", '<text letter-spacing="3" ', 1) + "".join(parts))
    return svg(W, h, body, title, desc, style)


# ---------------------------------------------------------------- 0 · system at a glance
def fig_overview():
    p = [zone(800, 80, 360, 276, "INTERPRETATION"), zone(800, 372, 360, 208, "MARKET")]
    p += [wire([(260, 266), (310, 266)]),
          wire([(520, 266), (570, 266)], start=True),
          wire([(750, 248), (766, 248), (766, 144), (816, 144)], start=True),
          wire([(750, 266), (782, 266), (782, 224), (816, 224)], start=True),
          wire([(750, 284), (798, 284), (798, 304), (816, 304)], start=True),
          wire([(415, 306), (415, 380)], red=True, start=True),
          wire([(520, 420), (660, 420), (660, 306)]),
          wire([(720, 306), (720, 432), (816, 432)]),
          wire([(816, 526), (286, 526), (286, 290), (310, 290)], start=True),
          wire([(980, 464), (980, 494)], start=True)]
    p += [label(590, 412, "orders, exports", size=11), label(768, 424, "listings", size=11),
          label(550, 518, "views, likes, approved prices", size=11)]
    p += [node(40, 226, 220, 80, "Catalogue, photos", ["form · Drive", "iPhone app"]),
          node(310, 226, 210, 80, "Airtable", ["single source", "of truth"], "store"),
          node(570, 226, 180, 80, "n8n", ["parallel", "workflows"]),
          node(816, 112, 328, 64, "AI vision", "closed vocabulary"),
          node(816, 192, 328, 64, "AI images", "quality gate"),
          node(816, 272, 328, 64, "Deterministic code", "text composer · pricing"),
          node(310, 380, 210, 80, "Control Tower", ["approve photos,", "texts, prices"], "focal"),
          node(816, 400, 328, 64, "Marketplaces", "Vinted, Catawiki"),
          node(816, 494, 328, 64, "Browser extension", "reads views and likes")]
    p.append(legend(616, [("focal", "a person decides"), ("store", "data"), ("node", "automated")]))
    return figure(640, "OVERVIEW · THE SYSTEM AT A GLANCE", p, "The system at a glance",
                  "Intake feeds Airtable; n8n workflows call AI and deterministic code; a person approves in the Control Tower; listings go to the marketplaces.")


# ---------------------------------------------------------------- 1 · manual chain
def fig_manual_chain():
    cols = [("PHYSICAL INTAKE", [("Unpack the lot", ""), ("Quality check, defects", ""), ("Catalogue, SKU by hand", "ERRORS"),
                                  ("Group by category", ""), ("Photograph every angle", "TIME")]),
            ("LISTING", [("Write title, description", "TIME"), ("Decide a price", "LOAD"),
                         ("Choose what to publish", "LOAD"), ("Export and publish", "TIME · ERRORS")]),
            ("AFTER THE SALE", [("Answer buyers", "ERRORS"), ("Record sale and fees", ""),
                                ("Pack, label, ship", ""), ("Handle returns", "")])]
    p, n, top, step, bh = [], 1, 104, 70, 56
    for c, (head, steps) in enumerate(cols):
        x = 40 + c * 380
        p.append(text(x, 88, f"0{c+1} · {head}", 12, PAPER, mono=True).replace("<text ", '<text letter-spacing="2" ', 1))
        for i, (t, pain) in enumerate(steps):
            y = top + i * step
            if i:
                p.append(wire([(x + 28, y - step + bh), (x + 28, y)]))
            p.append(f'<rect x="{x}" y="{y}" width="340" height="{bh}" rx="6" fill="{CARD}" stroke="{EDGE}" stroke-width="1.5"/>'
                     + text(x + 16, y + 34, f"{n:02d}", 13, MUTED, mono=True) + text(x + 52, y + 34, t, 16, WHITE, weight=600))
            pw = len(pain) * 6.6 + 14
            fits(t, 16, False, 266 - pw if pain else 270)
            if pain:
                p.append(f'<rect x="{x + 326 - pw:.1f}" y="{y + 18}" width="{pw:.1f}" height="20" rx="3" fill="none" stroke="{RED}"/>'
                         + text(x + 333 - pw / 2 - 7, y + 32, pain, 11, RED, "middle", mono=True))
            n += 1
        if c < 2:
            last = top + (len(steps) - 1) * step + bh / 2
            p.append(wire([(x + 340, last), (x + 360, last), (x + 360, top + bh / 2), (x + 380, top + bh / 2)]))
    p.append(text(40, 486, "Red tags: the three kinds of pain the process map found (time, errors, mental load).", 13, MUTED, mono=True))
    return figure(512, "FIGURE 1 · THE CHAIN BEFORE THE SYSTEM · 13 MANUAL STEPS", p, "The chain before the system",
                  "Thirteen manual steps in three phases, tagged with the kind of pain each one caused.")


# ---------------------------------------------------------------- 2.1 · layers
def fig_layers():
    rows = [("PEOPLE", [("Operator", "", "focal")]),
            ("CAPTURE", [("iPhone app", "photos with roles"), ("Browser extension", "views, likes, prices")]),
            ("WEB · VERCEL", [("Control Tower", "internal web app"), ("Edge functions", "pricing, access, queue")]),
            ("CORE", [("Airtable", "items, sales, queues, logs", "store"), ("n8n on a VPS", "scheduled + webhooks")]),
            ("MEDIA SERVICES", [("Photo editing", "mask, tone, framing"), ("Photo frame", "each photo unique"),
                                ("Measurement", "prototype", "ghost")]),
            ("STORAGE", [("Google Drive", "raw photos", "store"), ("Cloudflare R2", "edited images", "store")]),
            ("EXTERNAL", [("AI gateway", "vision, images"), ("Telegram", "alerts"), ("Marketplaces", "Vinted, Catawiki")])]
    p, y = [], 76
    for name, items in rows:
        p.append(f'<rect x="40" y="{y}" width="1120" height="76" rx="8" fill="#141210" stroke="{ZONE}"/>'
                 + text(60, y + 43, name, 12, PAPER, mono=True).replace("<text ", '<text letter-spacing="2" ', 1))
        x = 260
        for it in items:
            p.append(node(x, y + 10, 290, 56, it[0], it[1] or (), it[2] if len(it) > 2 else "node"))
            x += 300
        y += 86
    p.append(legend(y + 22, [("focal", "a person"), ("store", "data"), ("node", "service"), ("ghost", "prototype")]))
    return figure(y + 44, "FIGURE 2.1 · COMPONENTS BY LAYER", p, "Components by layer",
                  "Seven layers from people to external services, with every component of the system.")


# ---------------------------------------------------------------- 2.2 · around n8n
def fig_n8n_hub():
    p = [wire([(260, 140), (580, 140), (580, 250)]),
         wire([(260, 290), (500, 290)], red=True),
         wire([(260, 440), (560, 440), (560, 330)], start=True),
         wire([(160, 330), (160, 410)], start=True),
         wire([(700, 266), (760, 266), (760, 120), (900, 120)]),
         wire([(700, 282), (780, 282), (780, 220), (900, 220)], start=True),
         wire([(700, 298), (820, 298), (820, 320), (900, 320)]),
         wire([(700, 314), (740, 314), (740, 420), (900, 420)]),
         wire([(1030, 350), (1030, 390)]),
         wire([(640, 330), (640, 520)])]
    p += [label(176, 375, "via edge functions", "start", size=11), label(380, 432, "read, write", size=11),
          label(380, 282, "orders, exports", size=11), label(656, 470, "csv, listing files", "start", size=11),
          label(1046, 375, "versions", "start", size=11)]
    p += [node(500, 250, 200, 80, "n8n", ["workflows on", "a VPS"]),
          node(60, 110, 200, 60, "iPhone app", "photo orders"),
          node(60, 250, 200, 80, "Control Tower", ["a person", "approves"], "focal"),
          node(60, 410, 200, 60, "Airtable", "every state", "store"),
          node(900, 90, 260, 60, "AI gateway", "vision, image models"),
          node(900, 190, 260, 60, "Google Drive", "raw photos", "store"),
          node(900, 290, 260, 60, "Photo services", "editing, frame"),
          node(900, 390, 260, 60, "Cloudflare R2", "edited images", "store"),
          node(500, 520, 280, 60, "Marketplaces", "Vinted, Catawiki")]
    p.append(legend(626, [("focal", "a person decides"), ("store", "data"), ("node", "automated")]))
    return figure(650, "FIGURE 2.2 · WHAT N8N TALKS TO", p, "What n8n talks to",
                  "n8n at the centre: orders from the app and the Control Tower, state in Airtable, calls to AI and photo services, files to the marketplaces.")


# ---------------------------------------------------------------- 3 · data model
def fig_data_model():
    fields = ["SKU  (key)", "Product_Status", "Brand", "Category", "Condition", "Start_price", "Floor_price",
              "Semantic_Profile", "Pricing_State", "Logistics_Status"]
    p = []
    ix, iy, iw, ih = 450, 84, 300, 420
    left = [("CONTABILITA", "sales and returns", "sold or returned"), ("PRICING_QUEUE", "proposed price, demand", "price proposals"),
            ("VINTED_WARDROBE", "listing status", "listed as"), ("EXPORT_JOBS", "status, manifest", "exported by"),
            ("LOG_PIPELINE", "pipeline, error detail", "errors about")]
    for i, (n, f, rel) in enumerate(left):
        y = 104 + i * 80
        p.append(wire([(320, y + 30), (ix, y + 30)], start=True, end=False))
        p.append(label(385, y + 22, rel, size=10))
        p.append(node(40, y, 280, 60, n, f, left=True))
    right = [("SUBCATEGORY_MASTER", "category tree", "belongs to", 104), ("SIZE_GUIDE · BRAND_TIER", "size and brand rules", "normalised by", 184),
             ("VINTED_IMAGE_JOBS", "in VINTED_BATCHES", "photos for", 294)]
    for n, f, rel, y in right:
        p.append(wire([(ix + iw, y + 30), (880, y + 30)]))
        p.append(label(815, y + 22, rel, size=10))
        p.append(node(880, y, 270, 60, n, f, left=True))
    p.append(wire([(1150, 434), (1176, 434), (1176, 134), (1150, 134)], dashed=True))
    p.append(label(1166, 275, "belongs to", "end", size=10))
    p.append(node(880, 404, 270, 60, "CATALOGO", "new items, drafts", "store", left=True))
    p.append(f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="6" fill="{CARD}" stroke="{RED}" stroke-width="2"/>'
             f'<rect x="{ix}" y="{iy}" width="{iw}" height="48" rx="6" fill="{RED}"/><rect x="{ix}" y="{iy+36}" width="{iw}" height="12" fill="{RED}"/>'
             + text(ix + 18, iy + 31, "INVENTARIO", 17, WHITE, weight=700) + text(ix + iw - 18, iy + 31, "one row per item", 12, SUBRED, "end", True))
    for i, f in enumerate(fields):
        p.append(text(ix + 18, iy + 82 + i * 34, f, 14, PAPER if i == 0 else WHITE, mono=True))
        if i:
            p.append(f'<line x1="{ix+18}" y1="{iy + 60 + i*34}" x2="{ix+iw-18}" y2="{iy + 60 + i*34}" stroke="{EDGE}"/>')
    p.append(text(40, 540, "Each line: one item, many rows. CATALOGO is a separate home for new items, not a stage of INVENTARIO.", 13, MUTED, mono=True))
    return figure(566, "FIGURE 3 · TABLES AND RELATIONS", p, "Tables and relations",
                  "INVENTARIO at the centre, linked to sales, price proposals, listings, exports and error logs, and to reference tables.")


# ---------------------------------------------------------------- 4 · lifecycle (animated)
STATES = ["RAW_WAITING", "RAW_PROCESSED", "AI_GENERATED", "LISTING_READY", "LISTING_DONE", "SOLD", "ARCHIVED"]


def fig_lifecycle():
    x0, cw, top, step, ch = 460, 280, 120, 104, 48
    cy = [top + i * step + ch / 2 for i in range(len(STATES))]
    cx = x0 + cw / 2
    fwd = [("photos linked", "and checked"), ("listing photos", "ready"), ("a person approves", "the photos"),
           ("export confirmed,", "item online"), ("sale recorded", ""), ("closed", "")]
    cycle, n = 14.0, len(STATES)
    hold = 100 / n
    style = ""
    p = [wire([(cx, 78), (cx, top)]), label(cx + 16, 102, "catalogued", "start", size=11),
         f'<circle cx="{cx}" cy="74" r="5" fill="{MUTED}"/>']
    for i in range(n - 1):
        p.append(wire([(cx, cy[i] + ch / 2), (cx, cy[i + 1] - ch / 2)], red=(i == 2)))
        a, b = fwd[i]
        p.append(text(cx + 16, cy[i] + ch / 2 + 26, a, 13, WHITE if i == 2 else MUTED))
        if b:
            p.append(text(cx + 16, cy[i] + ch / 2 + 43, b, 13, WHITE if i == 2 else MUTED))
    # ways back, one lane each on the left
    back = [(3, 2, 432, -12, 12, "photo approval undone"), (4, 3, 432, -12, 12, "withdrawn, to republish"),
            (5, 4, 432, -12, 12, "sale cancelled before shipping"), (3, 1, 408, 0, 0, "photos regenerated or rechecked"),
            (5, 0, 384, 12, 12, "return received"), (6, 0, 360, 0, -12, "reopened")]
    p.append(text(40, cy[0] - 4, "WAYS BACK", 12, PAPER, mono=True).replace("<text ", '<text letter-spacing="2" ', 1))
    for k, (src, dst, lx, so, do, why) in enumerate(back, 1):
        p.append(wire([(x0, cy[src] + so), (lx, cy[src] + so), (lx, cy[dst] + do), (x0, cy[dst] + do)], dashed=True))
        my = (cy[src] + so + cy[dst] + do) / 2
        p.append(f'<circle cx="{lx}" cy="{my}" r="10" fill="{INK}" stroke="{MUTED}"/>' + text(lx, my + 4, str(k), 11, PAPER, "middle", True))
        p.append(f'<circle cx="52" cy="{cy[0] + 26 + k*34 - 5}" r="10" fill="{INK}" stroke="{MUTED}"/>'
                 + text(52, cy[0] + 26 + k * 34 - 1, str(k), 11, PAPER, "middle", True)
                 + text(72, cy[0] + 26 + k * 34, why, 13, MUTED))
    # shortcut and errors on the right
    ex, ey, ew, eh = 880, cy[1] - 30, 260, cy[2] - cy[1] + 60
    p.append(wire([(x0 + cw, cy[1] + 16), (772, cy[1] + 16), (772, cy[3]), (x0 + cw, cy[3])]))
    p.append(text(788, cy[2] + 58, "draft confirmed", 13, MUTED) + text(788, cy[2] + 75, "by a person", 13, MUTED))
    p.append(wire([(x0 + cw, cy[1] - 16), (ex, cy[1] - 16)]))
    p.append(wire([(ex, cy[1]), (x0 + cw, cy[1])]))
    p.append(wire([(x0 + cw, cy[2]), (ex, cy[2])], hop=(772, cy[2])))
    p.append(label(815, cy[1] - 24, "failed", size=11) + label(820, cy[2] - 8, "failed", size=11))
    p.append(node(ex, ey, ew, eh, "ERROR", ["AI, general, listing", "errors, to check", "fixed: back in", "the flow"], "ghost"))
    for i, s in enumerate(STATES):
        a, b = i * hold, i * hold + hold * 0.95
        style += (f"@keyframes lit{i}{{0%,100%{{fill:{CARD};stroke:{EDGE}}}{a+0.01:.2f}%,{b:.2f}%{{fill:{RED};stroke:{RED}}}"
                  f"{b+0.1:.2f}%{{fill:{CARD};stroke:{EDGE}}}}}.c{i}{{animation:lit{i} {cycle}s linear infinite}}")
        p.append(f'<rect class="c{i}" x="{x0}" y="{cy[i]-ch/2}" width="{cw}" height="{ch}" rx="6" fill="{CARD}" stroke="{EDGE}" stroke-width="1.5"/>'
                 + text(cx, cy[i] + 5, s, 15, PAPER, "middle", True))
    h = int(cy[-1] + ch / 2 + 40)
    return figure(h, "FIGURE 4 · THE LIFE OF AN ITEM", p, "The life of an item",
                  "Seven main states from catalogued to archived, six designed ways back, a shortcut for confirmed drafts and an error state.", style)


# ---------------------------------------------------------------- 5 · one item, box to sale
def fig_sequence():
    lanes = ["Operator", "Control Tower", "Airtable", "n8n", "AI gateway", "Marketplace"]
    lx = [110 + i * 196 for i in range(len(lanes))]
    msgs = [(1, 2, "catalogued · RAW_WAITING"), (0, 2, "photos linked by SKU · RAW_PROCESSED"), (1, 3, "photo order"),
            (3, 4, "image model, quality gate"), (3, 2, "photos on R2 · AI_GENERATED"), (1, 2, "approved · LISTING_READY"),
            (3, 4, "vision, every 5 min"), (3, 2, "profile + text, empty fields"), (1, 3, "export (SKUs)"),
            (0, 5, "publish · LISTING_DONE"), (3, 2, "06:00 price proposals"), (1, 2, "approve or reject"),
            (1, 2, "sale recorded · SOLD, to pack")]
    top, step = 150, 46
    bottom = top + len(msgs) * step
    p = []
    for x, n in zip(lx, lanes):
        p.append(f'<line x1="{x}" y1="112" x2="{x}" y2="{bottom}" stroke="{EDGE}" stroke-dasharray="3 5"/>')
    fy = top + 10 * step - 12
    p.append(f'<rect x="{lx[1]-60}" y="{fy}" width="{lx[3]-lx[1]+120}" height="{step+38}" rx="6" fill="none" stroke="{PAPER}" stroke-dasharray="4 4"/>'
             + label(lx[1] - 72, fy + (step + 38) / 2 + 7, "every day", "end", PAPER, 11))
    for k, (a, b, t) in enumerate(msgs):
        y = top + k * step + 16
        red = k in (5, 11)
        p.append(wire([(lx[a] + (6 if b > a else -6), y), (lx[b] - (6 if b > a else -6), y)], red=red))
        p.append(label((lx[a] + lx[b]) / 2, y - 8, t, color=WHITE if red else None, size=11))
        p.append(text(30, y + 4, f"{k+1:02d}", 12, MUTED, mono=True))
    for x, n in zip(lx, lanes):
        p.append(node(x - 82, 70, 164, 42, n, (), "focal" if n == "Operator" else "store" if n == "Airtable" else "node"))
    return figure(bottom + 30, "FIGURE 5 · ONE ITEM, FROM THE BOX TO THE SALE", p, "One item, from the box to the sale",
                  "Thirteen exchanges between the operator, the Control Tower, Airtable, n8n, the AI gateway and the marketplace.")


# ---------------------------------------------------------------- 6 · where AI is used
def fig_ai():
    qx, qy, qw, qh = 40, 242, 220, 100  # centre on the middle target
    tx, tw, th = 640, 520, 64
    targets = [("interpret an image", "Vision model", "closed vocabulary, JSON only", "node"),
               ("produce an image", "Image model", "quality gate, raw never overwritten", "node"),
               ("write a listing text", "Deterministic code", "same input, same text", "focal"),
               ("decide a price", "Classifier proposes", "a person approves", "focal"),
               ("measure a garment", "Marker-based measurement", "prototype, not in production", "ghost")]
    p, mid = [], 2
    for i, (why, n, s, k) in enumerate(targets):
        ty = 84 + i * 88 + th / 2
        ay = qy + qh / 2 + (i - mid) * 16
        lane = 300 + abs(i - mid) * -24 + 48 if i != mid else None
        pts = [(qx + qw, ay), (tx, ty)] if i == mid else [(qx + qw, ay), (lane, ay), (lane, ty), (tx, ty)]
        p.append(wire(pts))
        p.append(label((tx + (lane or qx + qw)) / 2 + 20, ty - 8, why, size=11))
        p.append(node(tx, ty - th / 2, tw, th, n, s, k))
    p.append(node(qx, qy, qw, qh, "What is the task?", (), "node"))
    p.append(legend(536, [("focal", "no model writes it"), ("node", "a model"), ("ghost", "prototype")]))
    return figure(560, "FIGURE 6 · WHICH TOOL FOR WHICH TASK", p, "Which tool for which task",
                  "Five tasks: images are read and produced by models; texts and prices come from deterministic code and a person.")


# ---------------------------------------------------------------- 7 · failure path
def fig_failure():
    p = [wire([(280, 240), (380, 240)]), label(330, 232, "error out", size=11),
         wire([(620, 222), (660, 222), (660, 132), (720, 132)]),
         wire([(620, 240), (720, 240)], red=True),
         wire([(620, 258), (660, 258), (660, 348), (720, 348)]),
         wire([(980, 240), (1000, 240)]),
         node(40, 200, 240, 80, "Any step", ["that can fail"]),
         node(380, 190, 240, 100, "Error log", ["workflow, node,", "SKU, detail"]),
         node(720, 100, 260, 64, "LOG_PIPELINE", "one row per failure", "store"),
         node(720, 208, 260, 64, "Item marked failed", "trigger reset", "focal"),
         node(720, 316, 260, 64, "Telegram alert", "bot message"),
         node(1000, 208, 160, 64, "Next item", "run goes on")]
    p.append(legend(424, [("focal", "the item never stays stuck"), ("store", "data"), ("node", "automated")]))
    return figure(448, "FIGURE 7 · WHAT HAPPENS WHEN A STEP FAILS", p, "What happens when a step fails",
                  "A failed step writes an error log, a log row and a Telegram alert, marks the item as failed and lets the run continue.")


# ---------------------------------------------------------------- 8 · build loop
def fig_build_loop():
    boxes = [("Friction observed", ["in real operations"], "node"), ("Brief", ["goal, allowed files,", "scope, how to verify"], "node"),
             ("Claude Code writes", ["on an isolated", "branch"], "node"), ("Record", ["decision, changelog,", "live contract"], "store"),
             ("Verify on real data", ["test copy first,", "then live"], "focal"), ("I review the diff", [], "node")]
    p, xs, ys, bw, bh = [], [40, 440, 840], [96, 296], 320, 96
    p += [wire([(360, 144), (440, 144)]), wire([(760, 144), (840, 144)]),
          wire([(1000, 192), (1000, 296)]), wire([(840, 344), (760, 344)]), wire([(440, 344), (360, 344)]),
          wire([(200, 296), (200, 192)])]
    for i, (n, s, k) in enumerate(boxes):
        x, y = xs[i % 3], ys[i // 3]
        p.append(node(x, y, bw, bh, n, s, k))
    for i, t in enumerate(["01", "02", "03", "06", "05", "04"]):
        p.append(text(xs[i % 3] + 14, ys[i // 3] + 22, t, 12, {3: DARKSUB, 4: SUBRED}.get(i, PAPER), mono=True))
    return figure(424, "FIGURE 8 · HOW A CHANGE IS MADE", p, "How a change is made",
                  "A loop of six steps: friction, brief, Claude Code writes, review, verification on real data, record.")


FIGURES = {"fig-0-overview": fig_overview, "fig-1-manual-chain": fig_manual_chain, "fig-2-layers": fig_layers,
           "fig-2-n8n": fig_n8n_hub, "fig-3-data-model": fig_data_model, "fig-4-lifecycle": fig_lifecycle,
           "fig-5-sequence": fig_sequence, "fig-6-ai": fig_ai, "fig-7-failure": fig_failure, "fig-8-build": fig_build_loop}

if __name__ == "__main__":
    for name, fn in FIGURES.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print(f"{len(FIGURES)} figures written to {OUT}")
