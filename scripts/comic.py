"""Small helpers for drawing comic-style SVGs. Standard library only.

Lettering is drawn as shapes (from glyphs.json), because GitHub does not load
web fonts inside README images.
"""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLYPHS = json.loads((Path(__file__).parent / "glyphs.json").read_text(encoding="utf-8"))

INK = "#000000"
PAPER = "#fdf6e0"
WHITE = "#ffffff"
CYAN = "#00aeef"
MAGENTA = "#ec008c"
YELLOW = "#fff200"

TOKEN = re.compile(r"[A-Za-z]|-?\d+")


def num(v):
    return f"{v:.1f}".rstrip("0").rstrip(".").replace("-0.", "-.") or "0"


def width(s, size, font="bangers", track=0):
    return sum(GLYPHS[font].get(c, GLYPHS[font]["?"])[0] for c in s) * size / 1000 + track * (len(s) - 1)


def outline(ch, x, y, size, font):
    k, out, cmd, want_x = size / 1000, [], "", True
    for tok in TOKEN.findall(GLYPHS[font].get(ch, GLYPHS[font]["?"])[1]):
        if tok.isalpha():
            cmd, want_x = tok, tok != "V"
            out.append(tok)
            continue
        v = int(tok) * k + (x if want_x else y)
        out.append((" " if out[-1][-1].isdigit() else "") + num(v))
        if cmd not in "HV":
            want_x = not want_x
    return "".join(out)


def text(s, x, y, size, font="comic", fill=INK, anchor="start", track=0, extra=""):
    w = width(s, size, font, track)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    d = []
    for c in s:
        d.append(outline(c, x, y, size, font))
        x += GLYPHS[font].get(c, GLYPHS[font]["?"])[0] * size / 1000 + track
    return f'<path fill="{fill}" {extra} d="{"".join(d)}"/>'


def shout(s, x, y, size, fill=WHITE, shadow=INK, depth=5, stroke=3, anchor="start", track=1):
    """Big display lettering: outlined, with a solid drop shadow."""
    o = f'stroke="{INK}" stroke-width="{stroke * 2}" stroke-linejoin="round" paint-order="stroke"'
    a = dict(font="bangers", anchor=anchor, track=track)
    return (text(s, x + depth, y + depth, size, fill=shadow, extra=o.replace("paint-order", "data-p"), **a)
            + text(s, x, y, size, fill=fill, extra=o, **a))


def box(x, y, w, h, fill=WHITE, stroke=3, rx=0, extra=""):
    return (f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="{rx}" fill="{fill}" '
            f'stroke="{INK}" stroke-width="{stroke}" {extra}/>')


def caption(s, x, y, size=18, fill=YELLOW, pad=10):
    w = width(s, size, "comic") + pad * 2
    return box(x, y, w, size + 13, fill, 2.5) + text(s, x + pad, y + size + 3, size)


def burst(cx, cy, r, fill, points=13, inner=0.74, stroke=3, squash=1.0):
    p = []
    for i in range(points * 2):
        a = math.pi * i / points - math.pi / 2
        q = r * (1 if i % 2 == 0 else inner) * (1.08 if i % 4 == 0 else 1)
        p.append(f"{num(cx + q * math.cos(a))},{num(cy + q * squash * math.sin(a))}")
    return f'<polygon points="{" ".join(p)}" fill="{fill}" stroke="{INK}" stroke-width="{stroke}" stroke-linejoin="round"/>'


def rays(cx, cy, r, n, fill, opacity=1):
    d = []
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 0.5) / n
        d.append(f"M{num(cx)} {num(cy)}L{num(cx + r * math.cos(a))} {num(cy + r * math.sin(a))}"
                 f"L{num(cx + r * math.cos(b))} {num(cy + r * math.sin(b))}Z")
    return f'<path d="{"".join(d)}" fill="{fill}" opacity="{opacity}"/>'


def halftone(x0, y0, x1, y1, step, fill, size_at, opacity=1):
    """Real halftone: dot size follows size_at(x, y), a number from 0 to 1."""
    d, row, y = [], 0, y0
    while y <= y1:
        x = x0 + (step / 2 if row % 2 else 0)
        while x <= x1:
            r = step * 0.62 * max(0, min(1, size_at(x, y)))
            if r > 0.7:
                d.append(f"M{num(x - r)} {num(y)}a{num(r)} {num(r)} 0 1 0 {num(2 * r)} 0a{num(r)} {num(r)} 0 1 0 {num(-2 * r)} 0")
            x += step
        y += step * 0.866
        row += 1
    return f'<path d="{"".join(d)}" fill="{fill}" opacity="{opacity}"/>'


def page(w, h, title, css, body, background):
    """One printed panel: white paper edge, thick ink border, everything clipped inside."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{title}</title><style>.c{{transform-box:fill-box;transform-origin:center}}{css}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        f'<defs><clipPath id="in"><rect x="5" y="5" width="{w - 10}" height="{h - 10}"/></clipPath></defs>'
        f'<rect width="{w}" height="{h}" fill="{WHITE}"/>'
        f'<g clip-path="url(#in)"><rect width="{w}" height="{h}" fill="{background}"/>{body}</g>'
        f'<rect x="5" y="5" width="{w - 10}" height="{h - 10}" fill="none" stroke="{INK}" stroke-width="4"/></svg>\n'
    )


def save(name, svg):
    path = ROOT / "art" / name
    path.parent.mkdir(exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") == svg:
        return False
    path.write_text(svg, encoding="utf-8")
    print(f"drew {name} ({len(svg) // 1024} KB)")
    return True
