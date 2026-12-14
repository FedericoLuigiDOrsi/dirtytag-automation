#!/usr/bin/env python3
"""Generate the self-hosted SVG assets of this repository (no third-party rendering).

Usage: python3 assets/make_assets.py   # writes assets/*.svg

Palette from the DirtyTag brand: black #0D0D0D, red #CC0000, archive paper #E8D9C0.
Animations are CSS inside the SVG, so they run where GitHub shows the image,
and stop under prefers-reduced-motion.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent
INK, RED, PAPER, PAPER2, WHITE, MUTED = "#0D0D0D", "#CC0000", "#E8D9C0", "#FBF7F0", "#FFFFFF", "#8A8172"
SANS = "Helvetica Neue, Helvetica, Arial, sans-serif"
MONO = "SFMono-Regular, Menlo, Consolas, monospace"
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def svg(w, h, body, title, desc, style=""):
    slug = title.lower().replace(" ", "-")[:30]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="{slug}-t {slug}-d">\n'
            f'<title id="{slug}-t">{title}</title>\n<desc id="{slug}-d">{desc}</desc>\n'
            f'<style>{style}{REDUCED}</style>\n{body}\n</svg>\n')


# ---------------------------------------------------------------- states (drawn by make_hero_film.py)
STATES = ["RAW_WAITING", "RAW_PROCESSED", "AI_GENERATED", "LISTING_READY", "LISTING_DONE", "SOLD"]



# ---------------------------------------------------------------- stats
def stats():
    W, H = 1200, 196
    cards = [  # only numbers from the verified table, with their caveat
        (360, "15-25 min → 90 s", "manual desk work per item", "estimate · photography excluded", True),
        (250, "≈ €0.90", "AI cost per item", "estimate", False),
        (290, "2,546", "items tracked in Airtable", "read on 24 Oct 2026", False),
        (264, "169", "items fixed after a full check", "2,545 items read", False),
    ]
    x, out = 0, []
    for w, big, label, note, focal in cards:
        c = RED if focal else INK
        out.append(f'<rect x="{x+0.5}" y="0.5" width="{w-1}" height="{H-1}" rx="8" fill="{PAPER2}" stroke="{PAPER}" stroke-width="1.5"/>'
                   f'<rect x="{x+20}" y="24" width="26" height="4" fill="{c}"/>'
                   f'<text x="{x+20}" y="90" font-family="{SANS}" font-size="{38 if focal else 46}" font-weight="800" fill="{c}">{big}</text>'
                   f'<text x="{x+20}" y="130" font-family="{SANS}" font-size="17" fill="{INK}">{label}</text>'
                   f'<text x="{x+20}" y="162" font-family="{MONO}" font-size="13" fill="{MUTED}">{note}</text>')
        x += w + 12
    return svg(W, H, "".join(out), "Results", "Four verified figures: manual work per item, AI cost per item, items tracked, items fixed.")


# ---------------------------------------------------------------- heartbeat
LANES = [  # (name, cadence, runs per hour) or (name, cadence, [hours of the day])
    ("Photo editing worker", "every minute", 60),
    ("Alert monitor", "every 2 minutes", 30),
    ("Semantic labeller", "every 5 minutes", 12),
    ("Worn photo sweep", "every 15 minutes", 4),
    ("Pricing engine", "daily 06:00", [6.0]),
    ("Drive credential check", "daily 07:30", [7.5]),
    ("Exports, photo orders, sales", "webhooks, on demand", [9.2, 10.1, 11.4, 12.0, 14.6, 15.3, 16.8, 17.5, 18.9]),
]


def heartbeat():
    W, top, lh, cycle = 1200, 70, 46, 24.0
    H = top + lh * len(LANES) + 56
    ax0, ax1 = 380, 1160
    hx = (ax1 - ax0) / 24
    style = (f"@keyframes sweep{{from{{transform:translateX(0)}}to{{transform:translateX({ax1-ax0}px)}}}}"
             f".now{{animation:sweep {cycle}s linear infinite}}"
             f"@keyframes march{{to{{stroke-dashoffset:-40}}}}.m{{animation:march 1.6s linear infinite}}")
    out = [f'<rect width="{W}" height="{H}" rx="14" fill="{INK}"/>',
           f'<text x="36" y="42" font-family="{MONO}" font-size="14" fill="{PAPER}" letter-spacing="3">A DAY IN THE SYSTEM · 24 HOURS IN 24 SECONDS</text>']
    for h in range(0, 25, 3):
        x = ax0 + h * hx
        out.append(f'<line x1="{x:.1f}" y1="{top-8}" x2="{x:.1f}" y2="{top+lh*len(LANES)}" stroke="#2A2724"/>'
                   f'<text x="{x:.1f}" y="{top+lh*len(LANES)+22}" font-family="{MONO}" font-size="12" fill="{MUTED}" text-anchor="middle">{h:02d}:00</text>')
    ev = 0
    for i, (name, cad, freq) in enumerate(LANES):
        y = top + i * lh + lh / 2
        out.append(f'<text x="36" y="{y-2:.1f}" font-family="{SANS}" font-size="16" font-weight="600" fill="{WHITE}">{name}</text>'
                   f'<text x="36" y="{y+16:.1f}" font-family="{MONO}" font-size="12" fill="{MUTED}">{cad}</text>')
        if isinstance(freq, int):
            period = hx / freq  # px between two runs on the 24h axis
            dash = max(period * 0.45, 0.8)
            out.append(f'<line class="m" x1="{ax0}" y1="{y:.1f}" x2="{ax1}" y2="{y:.1f}" stroke="{PAPER}" stroke-width="10" '
                       f'stroke-dasharray="{dash:.2f} {period-dash:.2f}" opacity="0.85"/>')
            continue
        out.append(f'<line x1="{ax0}" y1="{y:.1f}" x2="{ax1}" y2="{y:.1f}" stroke="#2A2724" stroke-width="2"/>')
        for t in freq:  # light up when the cursor passes
            p = t / 24 * 100
            style += (f"@keyframes f{ev}{{0%,{p:.2f}%,{min(p+3,100):.2f}%,100%{{fill:{PAPER};r:5px}}"
                      f"{p+0.01:.2f}%{{fill:{RED};r:10px}}}}.e{ev}{{animation:f{ev} {cycle}s linear infinite}}")
            out.append(f'<circle class="e{ev}" cx="{ax0 + t*hx:.1f}" cy="{y:.1f}" r="5" fill="{PAPER}"/>')
            ev += 1
    out.append(f'<g class="now"><line x1="{ax0}" y1="{top-12}" x2="{ax0}" y2="{top+lh*len(LANES)+4}" stroke="{RED}" stroke-width="2"/>'
               f'<circle cx="{ax0}" cy="{top-12}" r="4" fill="{RED}"/></g>')
    return svg(W, H, "\n".join(out), "A day in the system",
               "Workflows on a 24-hour axis: frequent ones as continuous pulses, daily ones lighting up when the cursor passes.", style)


# ---------------------------------------------------------------- chapter strips
CHAPTERS = [
    ("01", "Context and problem"), ("02", "Architecture and infrastructure"), ("03", "Data model"),
    ("04", "Item lifecycle"), ("05", "Operations running in parallel"), ("06", "Where AI is used, and where it is not"),
    ("07", "Reliability"), ("08", "How I build it"), ("09", "Results and limits"),
    ("A", "Semantic labeller workflow"), ("B", "Pricing engine workflow"),
]


def strip(num, title):
    W, H = 1200, 110
    word = "APPENDIX" if num.isalpha() else "CHAPTER"
    body = (f'<rect width="{W}" height="{H}" rx="12" fill="{INK}"/>'
            f'<rect width="130" height="{H}" rx="12" fill="{RED}"/><rect x="118" width="12" height="{H}" fill="{RED}"/>'
            f'<text x="65" y="72" font-family="{SANS}" font-size="48" font-weight="900" fill="{WHITE}" text-anchor="middle">{num}</text>'
            f'<text x="164" y="44" font-family="{MONO}" font-size="13" fill="{PAPER}" letter-spacing="3">DIRTYTAG · SYSTEM WRITE-UP · {word} {num}</text>'
            f'<text x="164" y="82" font-family="{SANS}" font-size="32" font-weight="700" fill="{WHITE}">{title}</text>'
            f'<circle cx="{W-48}" cy="{H/2}" r="9" fill="none" stroke="{PAPER}" stroke-width="2"/>')
    return svg(W, H, body, f"{word.title()} {num}", f"{word.title()} {num}: {title}.")


if __name__ == "__main__":
    files = {"stats.svg": stats(), "heartbeat.svg": heartbeat()}
    files.update({f"chapter-{n}.svg": strip(n, t) for n, t in CHAPTERS})
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8")
    assert all(t.count("<svg") == 1 and "</svg>" in t for t in files.values())  # ponytail: smoke check only
    print(f"{len(files)} files written to {OUT}")
