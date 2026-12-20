"""Draws the profile cards in assets/ (light) and assets/dark/. Run by
.github/workflows/redraw.yml.

They follow the portfolio as it is now: a sky of clouds and falling type, a
meadow set in type, the name boxed by hand, glass pills. The art is the site's
own, captured from it (src/art). Text is drawn as outlines and the art is
inlined, because GitHub shows SVGs as images, which cannot load fonts or files.
Needs GITHUB_TOKEN and uharfbuzz.
"""

import base64
import calendar
import json
import math
import os
import urllib.request
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import uharfbuzz as hb

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
LOGIN = "Rudrakshsachdev"
WEEKS = 26
# Between cards. It is drawn into the images, see-through, because a README
# cannot set margins: they sit edge to edge, and each row fills the width.
GAP = 16


def oklch(l, c, h):
    """The portfolio's tokens (globals.css) are in OKLCH; SVG wants sRGB."""
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    L = (l + 0.3963377774 * a + 0.2158037573 * b) ** 3
    M = (l - 0.1055613458 * a - 0.0638541728 * b) ** 3
    S = (l - 0.0894841775 * a - 1.2914855480 * b) ** 3
    rgb = (
        4.0767416621 * L - 3.3077115913 * M + 0.2309699292 * S,
        -1.2684380046 * L + 2.6097574011 * M - 0.3413193965 * S,
        -0.0041960863 * L - 0.7034186147 * M + 1.7076147010 * S,
    )
    out = ""
    for v in rgb:
        v = min(1, max(0, v))
        v = 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
        out += f"{round(v * 255):02x}"
    return "#" + out


@dataclass
class Theme:
    name: str
    mat: str
    ink: str  # --foreground
    primary: str
    on_primary: str  # --primary-foreground
    secondary: str
    solid: str  # the one tile that stands out, like the site's dark pills
    on_solid: str
    glass: str  # --glass-color
    glass_opacity: float
    rim_opacity: float
    empty: str  # --contribution-0, as white over the mat
    empty_opacity: float
    levels: list
    veil: float  # how much mat to lay over the sky, so text stays easy to read
    green: str = "#16a34a"


LIGHT = Theme(
    name="light",
    mat=oklch(0.77, 0.105, 255),
    ink=oklch(0.17, 0.065, 264),
    primary=oklch(0.36, 0.19, 264),
    on_primary="#ffffff",
    secondary=oklch(0.91, 0.05, 250),
    solid=oklch(0.17, 0.065, 264),
    on_solid="#ffffff",
    glass="#ffffff",
    glass_opacity=0.42,
    rim_opacity=0.8,
    empty="#ffffff",
    empty_opacity=0.32,
    levels=[None, oklch(0.66, 0.15, 257), oklch(0.56, 0.19, 259), oklch(0.45, 0.2, 262), oklch(0.31, 0.15, 264)],
    veil=0.18,
)

DARK = Theme(
    name="dark",
    mat=oklch(0.22, 0.07, 262),
    ink="#ffffff",
    primary=oklch(0.85, 0.09, 250),
    on_primary=oklch(0.2, 0.07, 263),
    secondary=oklch(0.91, 0.05, 250),
    solid=oklch(0.85, 0.09, 250),
    on_solid=oklch(0.2, 0.07, 263),
    glass=oklch(0.15, 0.06, 263),
    glass_opacity=0.6,
    rim_opacity=0.2,
    empty="#ffffff",
    empty_opacity=0.1,
    levels=[None, oklch(0.4, 0.13, 260), oklch(0.54, 0.17, 258), oklch(0.7, 0.145, 254), oklch(0.89, 0.065, 248)],
    veil=0.25,
)

T = LIGHT  # The theme being drawn.

# The hand-drawn box around the name, in percent (the hero's own path).
BOX = "M{} {}Q{} {} {} {}Q{} {} {} {}Q{} {} {} {}Q{} {} {} {}"
BOX_POINTS = [(0, 1.5), (30, -1), (100, 0), (100.8, 45), (100, 100), (55, 98.5), (0, 100), (-0.6, 50), (0, 0.5)]


class Face:
    def __init__(self, key, file, cap, **axes):
        face = hb.Face(hb.Blob.from_file_path(str(HERE / "fonts" / file)))
        self.key, self.font, self.upem, self.cap = key, hb.Font(face), face.upem, cap
        if axes:
            self.font.set_variations(axes)

    def shape(self, s):
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(self.font, buf)
        return [(i.codepoint, p.x_advance, p.x_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]

    def outline(self, gid):
        out = []
        n = lambda *v: " ".join(f"{x:.0f}" for x in v)
        f = hb.DrawFuncs()
        f.set_move_to_func(lambda x, y, d: out.append("M" + n(x, y)))
        f.set_line_to_func(lambda x, y, d: out.append("L" + n(x, y)))
        f.set_quadratic_to_func(lambda *a: out.append("Q" + n(*a[:4])))
        f.set_cubic_to_func(lambda *a: out.append("C" + n(*a[:6])))
        f.set_close_path_func(lambda d: out.append("Z"))
        self.font.draw_glyph(gid, f, None)
        return "".join(out)


HEAD = Face("h", "Bricolage.ttf", 660, wght=700, opsz=48, wdth=100)
BODY = Face("b", "InstrumentSans.ttf", 720, wght=450)
BODYM = Face("s", "InstrumentSans.ttf", 720, wght=550)
MONO = Face("m", "PaperMono.ttf", 710, wght=500)
MONOB = Face("n", "PaperMono.ttf", 710, wght=650)
PIXEL = Face("p", "GeistPixel.ttf", 722)
HAND = Face("c", "Caveat.ttf", 610)


def width(s, face, size, track=0):
    k = size / face.upem
    return sum(a * k + track for _, a, _ in face.shape(s)) - track


def wrap(s, face, size, room):
    lines = [""]
    for word in s.split():
        longer = f"{lines[-1]} {word}".strip()
        if width(longer, face, size) > room:
            lines.append(word)
        else:
            lines[-1] = longer
    return lines


class Card:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.defs, self.body = {}, []

    def add(self, s):
        self.body.append(s)

    def rect(self, x, y, w, h, fill, r=0, extra=""):
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{fill}" {extra}/>')

    def text(self, x, y, s, face, size, fill=None, anchor="start", track=0, extra=""):
        """Returns the x where it ends."""
        fill = fill or T.ink
        w, k = width(s, face, size, track), size / face.upem
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        uses, pen = [], 0
        for gid, advance, dx in face.shape(s):
            key = f"{face.key}{gid}"
            if key not in self.defs:
                self.defs[key] = face.outline(gid)
            if self.defs[key]:
                uses.append(f'<use href="#{key}" x="{pen + dx:.0f}"/>')
            pen += advance + track / k
        self.add(f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.5f} {-k:.5f})" fill="{fill}" {extra}>{"".join(uses)}</g>')
        return x + w

    def label(self, x, y, s, size=13, fill=None, anchor="start"):
        """The site's small print: mono, upper case, set wide."""
        return self.text(x, y, s.upper(), MONOB, size, fill, anchor, track=size * 0.1)

    def sky(self, x=0, y=0):
        """The site's sky: clouds and falling type. `x` and `y` pick which part."""
        w, h = self.w, self.h
        self.rect(0, 0, w, h, T.mat)
        self.add(image(f"sky-{T.name}.webp", -x, -y, 1000, 465))
        self.rect(0, 0, w, h, T.mat, extra=f'opacity="{T.veil}"')

    def glass(self, x, y, w, h, r=14):
        """A pane of the site's glass: tinted, with a bright rim."""
        self.rect(x, y, w, h, T.glass, r, f'fill-opacity="{T.glass_opacity}"')
        self.add(
            f'<rect x="{x + .75:g}" y="{y + .75:g}" width="{w - 1.5:g}" height="{h - 1.5:g}" rx="{r - .75:g}" '
            f'fill="none" stroke="#fff" stroke-opacity="{T.rim_opacity}" stroke-width="1.5"/>'
        )

    def solid(self, x, y, w, h, r=14):
        self.rect(x, y, w, h, T.solid, r)

    def save(self, name, r=22, left=0, right=0, bottom=GAP):
        """`left`, `right` and `bottom` are the gap around the card."""
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.defs.items() if d)
        w, h = self.w + left + right, self.h + bottom
        folder = OUT if T is LIGHT else OUT / "dark"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="{-left:g} 0 {w:g} {h:g}" role="img">'
            f'<title>{self.title.replace("&", "&amp;")}</title>'
            f'<defs><clipPath id="clip"><rect width="{self.w:g}" height="{self.h:g}" rx="{r}"/></clipPath>{defs}</defs>'
            f'<g clip-path="url(#clip)">{"".join(self.body)}</g></svg>\n'
        )

    def save_half(self, name, side, bottom=GAP):
        self.save(name, left=GAP / 2 * side, right=GAP / 2 * (1 - side), bottom=bottom)


_art = {}


def image(file, x, y, w, h, extra=""):
    if file not in _art:
        _art[file] = base64.b64encode((HERE / "art" / file).read_bytes()).decode()
    return f'<image href="data:image/webp;base64,{_art[file]}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" preserveAspectRatio="none" {extra}/>'


def arrow(card, x, y, size, color):
    """The up-right arrow in the portfolio's contact button."""
    card.add(f'<path transform="translate({x:g} {y:g}) scale({size / 24:g})" d="M7 7h10v10M7 17 17 7" fill="none" stroke="{color}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')


def action(card, x, y, label, h=38):
    """The contact button: a primary pill, its arrow in a lighter well."""
    w = width(label.upper(), MONOB, 13, 1.3) + h + 24
    card.rect(x, y, w, h, T.primary, h / 2)
    card.add(f'<rect x="{x + .75:g}" y="{y + .75:g}" width="{w - 1.5:g}" height="{h - 1.5:g}" rx="{h / 2 - .75:g}" fill="none" stroke="#fff" stroke-opacity="0.3" stroke-width="1.5"/>')
    card.add(f'<circle cx="{x + h / 2:g}" cy="{y + h / 2:g}" r="{h / 2 - 5:g}" fill="{T.on_primary}" fill-opacity="0.18"/>')
    arrow(card, x + h / 2 - 8, y + h / 2 - 8, 16, T.on_primary)
    card.label(x + h + 6, y + h / 2 + 4.6, label, 13, T.on_primary)
    return w


def ring(card, x, y, size):
    card.add(
        f'<g transform="translate({x:g} {y:g}) scale({size / 32:g})"><circle cx="16" cy="16" r="15" fill="{T.ink}"/>'
        f'<circle cx="16" cy="16" r="7" stroke-width="5" fill="none" stroke="{T.secondary}"/></g>'
    )


def flower(card, x, y, size):
    petals = "".join(f'<ellipse cx="16" cy="16" rx="3.6" ry="15.5" transform="rotate({a} 16 16)"/>' for a in (0, 45, 90, 135))
    card.add(f'<g transform="translate({x:g} {y:g}) scale({size / 32:g})" fill="{T.ink}">{petals}<circle cx="16" cy="16" r="3.5" fill="{T.secondary}"/></g>')


def hero():
    c = Card(1000, 680, "Hi, I'm Rudraksh")
    # The meadow, scaled to the card's height and centred.
    aw = 1496 * c.h / 696
    c.rect(0, 0, c.w, c.h, T.mat)
    c.add(image(f"hero-{T.name}.webp", (c.w - aw) / 2, 0, aw, c.h))
    mid = c.w / 2

    # Hand-drawn portrait illustration, framed in glass & ink.
    px, py, pr = mid, 114, 80
    c.add(f'<circle cx="{px:g}" cy="{py:g}" r="{pr + 9:g}" fill="{T.glass}" fill-opacity="{T.glass_opacity}" stroke="#fff" stroke-opacity="{T.rim_opacity}" stroke-width="1.5"/>')
    c.add(f'<clipPath id="portrait-clip"><circle cx="{px:g}" cy="{py:g}" r="{pr:g}"/></clipPath>')
    c.add(image(f"portrait-{T.name}.webp", px - pr, py - pr, pr * 2, pr * 2, f'clip-path="url(#portrait-clip)"'))
    c.add(f'<circle cx="{px:g}" cy="{py:g}" r="{pr:g}" fill="none" stroke="{T.ink}" stroke-width="2.6"/>')

    # "Hi, I'm", by hand, with its pencil underline.
    c.text(mid, 234, "hi, I'm", HAND, 30, anchor="middle")
    c.add(f'<path transform="translate({mid - 36:g} 240)" d="M2 4Q36 0 70 3M9 8Q38 4 63 8" fill="none" stroke="{T.ink}" stroke-width="1.6" stroke-linecap="round"/>')

    # The name, boxed by hand.
    size = 64
    name = width("RUDRAKSH", PIXEL, size)
    bw, bh = name + 56, 88
    bx, by = mid - bw / 2, 254
    d = BOX.format(*(round(v, 2) for px_, py_ in BOX_POINTS for v in (bx + px_ * bw / 100, by + py_ * bh / 100)))
    c.add(f'<path d="{d}" fill="none" stroke="{T.ink}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    stroke = 3 * PIXEL.upem / size
    c.text(mid, by + bh / 2 + size * PIXEL.cap / 2000, "RUDRAKSH", PIXEL, size, anchor="middle",
           extra=f'stroke="{T.ink}" stroke-width="{stroke:.0f}" stroke-linejoin="round"')

    # Under it, the small print.
    s = "Full-Stack & AI/ML engineer"
    w = width(s.upper(), MONOB, 13, 1.3) + 16
    c.add(f'<circle cx="{mid - w / 2 + 5:g}" cy="367.5" r="5" fill="{T.ink}"/>')
    c.label(mid - w / 2 + 16, 372, s)

    # The promise, as large as the site sets it.
    x = c.text(mid - 22, 422, "I build systems that", HEAD, 42, anchor="middle", track=-1)
    ring(c, x + 10, 390, 34)
    x = c.text(mid - 22, 468, "scale & stay resilient.", HEAD, 42, anchor="middle", track=-1)
    flower(c, x + 10, 436, 36)

    # Glass pills, like the bar along the bottom of the site.
    pills = ("Full-Stack @ Hanku.ai", "building PromptFence", "Gurugram, India")
    widths = [width(p, BODYM, 14.5) + (46 if i == 0 else 30) for i, p in enumerate(pills)]
    x = mid - (sum(widths) + 8 * (len(pills) - 1)) / 2
    for i, (p, w) in enumerate(zip(pills, widths)):
        c.glass(x, 496, w, 36, 18)
        if i == 0:
            c.add(f'<circle cx="{x + 20:g}" cy="514" r="4.5" fill="{T.green}"/>')
        c.text(x + (32 if i == 0 else 15), 519, p, BODYM, 14.5)
        x += w + 8

    w = width("rudrakshsachdeva.vercel.app".upper(), MONOB, 13, 1.3) + 38 + 24
    action(c, mid - w / 2, 550, "rudrakshsachdeva.vercel.app")
    c.save("hero.svg")


def button(name, slot, label, note="", primary=False, last=False):
    """`slot` is its share of the row, gap included. A pill, like the site's."""
    gap = 0 if last else GAP
    c = Card(slot - gap, 50, label)
    if primary:
        c.rect(0, 0, c.w, 50, T.primary)
        fg, well = T.on_primary, T.on_primary
    else:
        c.sky(40 + slot, 120)
        c.glass(0, 0, c.w, 50, 25)
        fg, well = T.ink, T.ink
    c.add(f'<circle cx="25" cy="25" r="19" fill="{well}" fill-opacity="{0.18 if primary else 0.1}"/>')
    arrow(c, 15, 15, 20, fg)
    x = c.label(56, 30.5, label, 14.5, fg)
    if note:
        c.text(x + 10, 30.5, note, BODY, 14.5, fg)
    c.save(name, 25, right=gap)


def stats(days, today):
    c = Card(1000, 272, "On GitHub")
    c.sky(0, 40)
    c.text(42, 62, "On GitHub", HEAD, 32, track=-0.5)
    c.label(958, 59, f"as of {day(today)}", 12, anchor="end")

    months = Counter()
    for d, n, _ in days:
        months[d.year, d.month] += n
    (y, m), best = max(months.items(), key=lambda i: i[1])
    record = max(days, key=lambda i: i[1])
    tiles = (
        (sum(n for _, n, _ in days), "contributions in", "the last year"),
        (best, "my most productive month,", f"{calendar.month_name[m]} {y}"),
        (record[1], "my record for a single day,", day(record[0])),
    )
    w = (916 - 2 * GAP) / 3
    for i, (n, a, b) in enumerate(tiles):
        x, fg = 42 + i * (w + GAP), T.on_solid if i == 0 else T.ink
        if i == 0:
            c.solid(x, 88, w, 144, 18)
        else:
            c.glass(x, 88, w, 144, 18)
        c.text(x + 20, 150, f"{n:,}", HEAD, 58, fg, track=-1.5)
        c.text(x + 20, 188, a, BODY, 15.5, fg)
        c.text(x + 20, 210, b, BODY, 15.5, fg)
    c.save("stats.svg")


def head_action(c, label):
    """The small primary pill in a card's corner."""
    w = width(label.upper(), MONOB, 12.5, 1.25) + 52
    x = 450 - w
    c.rect(x, 30, w, 38, T.primary, 19)
    c.label(x + 16, 53.5, label, 12.5, T.on_primary)
    arrow(c, 450 - 33, 39, 20, T.on_primary)


def half(name, label, number, unit, action_label, parts, caption, shift, side):
    """`parts` are the (size, color) segments of the bar."""
    c = Card(492, 206, label)
    c.sky(side * 500 + 4, shift)
    c.label(42, 54, label, 13.5)
    head_action(c, action_label)
    x = c.text(41, 118, number, HEAD, 58, track=-1.5)
    c.text(x + 14, 117, unit, BODYM, 18)
    total, x = sum(n for n, _ in parts) or 1, 42
    for i, (n, color) in enumerate(parts):
        w = (408 - 3 * (len(parts) - 1)) * n / total
        c.rect(x, 138, w, 10, color, 5)
        x += w + 3
    c.text(42, 178, caption, BODY, 15)
    c.save_half(name, side)


INTERNSHIPS = [
    ("Hanku.ai", "Full-Stack & Service Engineer", "Remote, US", "Sept 2026 - Present",
     "Developing and maintaining scalable LMS solutions and backend services for a US-based edtech platform."),
    ("HSHEC · Govt. of Haryana", "Full-Stack Developer", "Gurugram, IN", "May - Jul 2026",
     "Led the development and deployment of two HSHEC education portals (MSCMEP & NEP Excellence Awards) on physical servers."),
]

PROJECTS = [
    ("promptfence", "PromptFence", "TypeScript · Python · FastAPI · Docker",
     "AI application security testing lab evaluating LLM prompt injections, jailbreaks, and firewall boundaries."),
    ("descriptai", "DescriptAI", "Python · PyTorch · TypeScript · Docker",
     "End-to-end deep learning system generating grounded e-commerce product descriptions from technical specs."),
    ("assignflow", "IILM_AssignFlow", "React · JavaScript · Python",
     "Academic assignment workflow and submission automation platform deployed for classroom digital workflows."),
    ("smart-safety", "Smart Safety System", "Arduino C++ · MQ-135 · Bluetooth",
     "Real-time IoT fire and gas hazard detection system with audio-visual alarms and Bluetooth alerts."),
]


def internships():
    c = Card(1000, 336, "Internships")
    c.sky(0, 100)
    c.text(42, 62, "Internships", HEAD, 32, track=-0.5)
    for i, (company, role, place, dates, text) in enumerate(INTERNSHIPS):
        x, fg = 42 + i * 466, T.on_solid if i == 0 else T.ink
        if i == 0:
            c.solid(x, 88, 450, 208, 18)
        else:
            c.glass(x, 88, 450, 208, 18)
        c.text(x + 24, 129, company, HEAD, 28, fg, track=-0.4)
        c.text(x + 24, 158, role, BODYM, 15.5, fg)
        c.label(x + 24, 180, f"{place} · {dates}", 11.5, fg)
        for j, line in enumerate(wrap(text, BODY, 17, 402)):
            c.text(x + 24, 219 + j * 25, line, BODY, 17, fg)
    c.save("internships.svg")


def project(slug, name, stack, text, shift, side, bottom):
    c = Card(492, 202, name)
    c.sky(side * 500 + 4, shift)
    c.text(42, 60, name, HEAD, 28, track=-0.4)
    head_action(c, "code")
    for j, line in enumerate(wrap(text, BODY, 17, 408)):
        c.text(42, 100 + j * 25, line, BODY, 17)
    c.label(42, 172, stack, 12)
    c.save_half(f"project-{slug}.svg", side, bottom)


def heatmap(days):
    # Whole weeks, from Sunday.
    last = days[-1][0]
    start = last - timedelta(days=(last.weekday() + 1) % 7 + 7 * (WEEKS - 1))
    days = [d for d in days if d[0] >= start]
    total = sum(n for _, n, _ in days)

    c = Card(1000, 436, f"{total:,} contributions in the last 6 months")
    c.sky(0, 20)
    x = c.text(42, 66, f"{total:,}", HEAD, 34, T.primary, track=-0.6)
    c.text(x + 11, 66, "contributions in the last 6 months", HEAD, 21)

    pitch, size = 920 / WEEKS, 920 / WEEKS - 4
    seen, names = None, []
    for w in range(WEEKS):
        d = start + timedelta(weeks=w)
        if d.month != seen:
            seen = d.month
            names.append((w, calendar.month_abbr[d.month]))
    for i, (w, s) in enumerate(names):
        if i + 1 == len(names) or names[i + 1][0] - w >= 2:
            c.text(42 + w * pitch, 103, s, BODYM, 14)

    for d, n, level in days:
        i = (d - start).days
        x, y = 42 + i // 7 * pitch, 118 + i % 7 * pitch
        swatch(c, x, y, size, level)
        if n:
            light_cell = level <= (1 if T is LIGHT else 2)
            fg = T.ink if light_cell else ("#ffffff" if T is LIGHT else T.on_primary)
            c.text(x + size / 2, y + size / 2 + 4, str(n), MONOB, 12, fg, "middle")

    c.text(42, 402, "contributions per day", BODY, 14.5)
    x = c.text(958, 402, "more", BODY, 14.5, anchor="end") - width("more", BODY, 14.5) - 10 - 5 * 20 + 4
    for level in range(5):
        swatch(c, x + level * 20, 389, 16, level)
    c.text(x - 10, 402, "less", BODY, 14.5, anchor="end")
    c.save("heatmap.svg", bottom=0)


def swatch(c, x, y, size, level):
    r = 5 if size > 20 else 3
    if level:
        c.rect(round(x, 2), y, round(size, 2), round(size, 2), T.levels[level], r)
    else:
        c.rect(round(x, 2), y, round(size, 2), round(size, 2), T.empty, r, f'fill-opacity="{T.empty_opacity}"')


def day(d):
    return f"{d.day} {calendar.month_abbr[d.month]} {d.year}"


QUERY = """query($login: String!) {
  user(login: $login) {
    contributionsCollection { contributionCalendar {
      weeks { contributionDays { date contributionCount contributionLevel } } } }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes {
        name
        pushedAt
        defaultBranchRef {
          target {
            ... on Commit {
              messageHeadline
              committedDate
            }
          }
        }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}"""
RANK = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
EXCLUDED_LANG_REPOS = {"rudrakshsachdev"}


def fetch():
    if not os.environ.get("GITHUB_TOKEN"):
        today = date.today()
        return [(today - timedelta(days=i), 0, 0) for i in range(364, -1, -1)], [], None
    data = query(QUERY, login=LOGIN)
    user = data["user"]
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [
        (date.fromisoformat(d["date"]), d["contributionCount"], RANK.index(d["contributionLevel"]))
        for w in weeks
        for d in w["contributionDays"]
    ]
    lang_totals = Counter()
    latest_commit = None
    for repo in (user.get("repositories") or {}).get("nodes") or []:
        if not repo or (repo.get("name") or "").lower() in EXCLUDED_LANG_REPOS:
            continue
        if latest_commit is None:
            target = ((repo.get("defaultBranchRef") or {}).get("target") or {})
            if target.get("messageHeadline"):
                latest_commit = {
                    "repo": repo["name"],
                    "message": target["messageHeadline"],
                    "date": (target.get("committedDate") or "")[:10],
                }
        for edge in (repo.get("languages") or {}).get("edges") or []:
            lang_name = edge["node"]["name"]
            lang_totals[lang_name] += int(edge["size"])
    languages = lang_totals.most_common()
    return days, languages, latest_commit


def query(text, **variables):
    body = {"query": text, "variables": variables}
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps(body).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        raise SystemExit(result["errors"])
    return result["data"]


def draw(days, languages, latest_commit):
    hero()
    button("link-site.svg", 350, "rudrakshsachdeva.vercel.app", primary=True)
    button("link-linkedin.svg", 220, "LinkedIn")
    button("link-spool.svg", 270, "PromptFence", "on GitHub")
    button("link-blog.svg", 160, "GitHub", last=True)
    stats(days, datetime.now(timezone(timedelta(hours=5, minutes=30))).date())
    research_qhealthsecure()
    qhealthsecure_pipeline()
    half("spool.svg", "FacultyConnect", "64+", "commits", "repo", [(40, T.solid), (24, T.levels[2])],
         "role-based campus portal & scheduler", 120, side=0)
    half("open-source.svg", "Hackathons", "4x", "national wins", "see",
         [(2, T.levels[2]), (2, T.levels[1])], "Road Guardian (1st) · TriNetra-AI (2nd)", 200, side=1)
    internships()
    milestones()
    leadership()
    for i, args in enumerate(PROJECTS):
        project(*args, shift=(260, 40, 200, 120)[i], side=i % 2, bottom=GAP)
    languages_mix(languages)
    streak_rhythm(days)
    now_activity(latest_commit)
    coding_radar()
    heatmap(days)
    weekly(days)
    monthly_trend(days)
    footer()


def monthly_trend(days):
    c = Card(1000, 260, "Monthly Trend")
    c.sky(220, 80)
    c.text(42, 60, "Monthly momentum", HEAD, 32, track=-0.5)
    c.label(42, 84, "LAST 6 MONTHS CONTRIBUTION TREND", 11.5)

    buckets = {}
    for d, cnt, _ in days:
        key = d.strftime("%Y-%m")
        buckets[key] = buckets.get(key, 0) + cnt
    items = sorted(buckets.items())[-6:] or [("2026-07", 0)] * 6
    peak = max(v for _, v in items) or 1

    left, right = 72, 928
    top, bottom = 112, 206
    step_x = (right - left) / max(len(items) - 1, 1)

    pts = []
    for i, (m, val) in enumerate(items):
        x = left + i * step_x
        y = bottom - (val / peak) * (bottom - top)
        pts.append((x, y, m, val))

    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in pts)
    area = f"{left:.1f},{bottom} " + poly + f" {right:.1f},{bottom}"

    c.add(f'<polygon points="{area}" fill="{T.levels[2]}" opacity="0.22"/>')
    c.add(
        f'<polyline points="{poly}" fill="none" stroke="{T.primary}" stroke-width="3" '
        f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1200" stroke-dashoffset="1200">'
        f'<animate attributeName="stroke-dashoffset" from="1200" to="0" dur="1.6s" fill="freeze"/></polyline>'
    )

    for i, (x, y, m, val) in enumerate(pts):
        label = datetime.strptime(m, "%Y-%m").strftime("%b")
        c.add(
            f'<g><title>{label}: {val} contributions</title>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{T.solid}" stroke="{T.ink}" stroke-width="2">'
            f'<animate attributeName="r" values="5;7;5" dur="3s" begin="{i * 0.25:.2f}s" repeatCount="indefinite"/></circle></g>'
        )
        c.text(x, y - 14, str(val), MONOB, 11.5, anchor="middle")
        c.text(x, bottom + 24, label, BODYM, 13, anchor="middle")

    c.save("monthly-trend.svg")


def research_qhealthsecure():
    c = Card(1000, 320, "BIRAC E-YUVA — Q-HealthSecure Research Spotlight")
    c.sky(60, 40)

    # Subtle animated shimmer line along the top rim.
    c.add(
        f'<rect x="-240" y="0" width="240" height="3" fill="{T.primary}" opacity="0.85">'
        f'<animate attributeName="x" from="-240" to="1000" dur="5.5s" repeatCount="indefinite"/></rect>'
    )

    # Left column: BIRAC E-YUVA badge + Title + Abstract + Tags
    badge = "BIRAC E-YUVA · SELECTED RESEARCH INNOVATOR"
    bw = width(badge, MONOB, 10.5, 1.05) + 40
    c.glass(42, 42, bw, 30, 15)
    c.add(
        f'<circle cx="57" cy="57" r="4" fill="{T.green}">'
        f'<animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/></circle>'
    )
    c.label(69, 61, badge, 10.5)

    c.text(42, 128, "Q-HealthSecure", HEAD, 42, track=-0.8)

    abstract = (
        "A Quantum-AI framework for biomedical data analytics and "
        "post-quantum secure healthcare systems."
    )
    for j, line in enumerate(wrap(abstract, BODY, 17, 488)):
        c.text(42, 168 + j * 25, line, BODY, 17)

    tags = ("Quantum ML", "Biomedical AI", "Post-Quantum Crypto")
    tx = 42
    for tag in tags:
        tw = width(tag, BODYM, 13) + 28
        c.glass(tx, 244, tw, 34, 17)
        c.text(tx + 14, 266, tag, BODYM, 13)
        tx += tw + 8

    # Right column: Animated 3-qubit Quantum-AI circuit panel
    px, py, pw, ph = 566, 36, 392, 248
    c.glass(px, py, pw, ph, 18)
    c.label(px + 24, py + 30, "Quantum-AI Circuit", 11)
    c.add(
        f'<circle cx="{px + pw - 24}" cy="{py + 26}" r="4" fill="{T.primary}">'
        f'<animate attributeName="opacity" values="1;0.3;1" dur="2.6s" repeatCount="indefinite"/></circle>'
    )

    ys = (py + 76, py + 126, py + 176)
    wx1, wx2 = px + 54, px + pw - 34

    # Qubit wires & traveling signal pulses
    for idx, qy in enumerate(ys):
        c.text(px + 22, qy + 4, f"q{idx}", MONOB, 11.5)
        c.add(f'<line x1="{wx1}" y1="{qy}" x2="{wx2}" y2="{qy}" stroke="{T.ink}" stroke-opacity="0.32" stroke-width="1.6"/>')
        delay = f"{idx * 0.7:.1f}s"
        c.add(
            f'<circle cx="{wx1}" cy="{qy}" r="4" fill="{T.primary}">'
            f'<animate attributeName="cx" values="{wx1};{wx2}" dur="3.4s" begin="{delay}" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.88;1" dur="3.4s" begin="{delay}" repeatCount="indefinite"/></circle>'
        )

    # Single-qubit gates: H, RY, H
    gx = wx1 + 26
    for qy, g_label in zip(ys, ("H", "RY", "H")):
        c.rect(gx, qy - 16, 36, 32, T.solid if g_label == "RY" else T.glass, 7,
               "" if g_label == "RY" else f'fill-opacity="0.82" stroke="{T.ink}" stroke-opacity="0.4" stroke-width="1.2"')
        c.text(gx + 18, qy + 4.5, g_label, MONOB, 11.5, T.on_solid if g_label == "RY" else T.ink, anchor="middle")

    # Entangling CNOT links
    for cx_pos, q_ctrl, q_tgt in ((wx1 + 92, ys[0], ys[1]), (wx1 + 126, ys[1], ys[2])):
        c.add(f'<line x1="{cx_pos}" y1="{q_ctrl}" x2="{cx_pos}" y2="{q_tgt}" stroke="{T.ink}" stroke-opacity="0.7" stroke-width="1.8"/>')
        c.add(f'<circle cx="{cx_pos}" cy="{q_ctrl}" r="4.5" fill="{T.ink}"/>')
        c.add(f'<circle cx="{cx_pos}" cy="{q_tgt}" r="9" fill="{T.mat}" stroke="{T.ink}" stroke-width="1.8"/>')
        c.add(f'<line x1="{cx_pos - 6}" y1="{q_tgt}" x2="{cx_pos + 6}" y2="{q_tgt}" stroke="{T.ink}" stroke-width="1.6"/>')
        c.add(f'<line x1="{cx_pos}" y1="{q_tgt - 6}" x2="{cx_pos}" y2="{q_tgt + 6}" stroke="{T.ink}" stroke-width="1.6"/>')

    # QML variational block
    qx = wx1 + 158
    c.solid(qx, ys[0] - 18, 52, 136, 10)
    c.text(qx + 26, ys[1] + 5, "QML", MONOB, 12.5, T.on_solid, anchor="middle")

    # PQC security block
    px_blk = qx + 68
    c.rect(px_blk, ys[0] - 18, 48, 136, T.glass, 10,
           f'fill-opacity="0.72" stroke="{T.primary}" stroke-width="1.6"')
    c.text(px_blk + 24, ys[1] + 5, "PQC", MONOB, 12, T.ink, anchor="middle")

    # Output measurement nodes
    for idx, qy in enumerate(ys):
        c.add(
            f'<circle cx="{wx2}" cy="{qy}" r="5.5" fill="{T.green}">'
            f'<animate attributeName="r" values="4.5;6.5;4.5" dur="2.6s" begin="{idx * 0.35:.2f}s" repeatCount="indefinite"/></circle>'
        )

    c.label(px + 24, py + ph - 20, "Encode → Entangle → Infer → Encrypt", 9.5)
    c.save("research-qhealthsecure.svg")


def qhealthsecure_pipeline():
    c = Card(1000, 152, "Q-HealthSecure Architecture Pipeline")
    c.sky(140, 160)
    c.label(38, 34, "Q-HealthSecure · End-to-End Framework Pipeline", 11)

    steps = (
        ("01", "Biomedical Data"),
        ("02", "Quantum Encoding"),
        ("03", "Hybrid QML"),
        ("04", "Post-Quantum Crypto"),
        ("05", "Secure Clinical UI"),
    )
    sw, sh, gap = 166, 62, 24
    sx, sy = 37, 56
    for i, (num, label) in enumerate(steps):
        x = sx + i * (sw + gap)
        if i in (2, 3):
            c.solid(x, sy, sw, sh, 12)
            fg = T.on_solid
        else:
            c.glass(x, sy, sw, sh, 12)
            fg = T.ink
        c.label(x + 14, sy + 24, num, 10, fg)
        c.text(x + 14, sy + 46, label, BODYM, 13, fg)
        if i < len(steps) - 1:
            ax1 = x + sw + 3
            ax2 = x + sw + gap - 3
            ay = sy + sh / 2
            c.add(f'<line x1="{ax1}" y1="{ay}" x2="{ax2}" y2="{ay}" stroke="{T.ink}" stroke-opacity="0.55" stroke-width="1.6" stroke-dasharray="3 3"/>')
            c.add(
                f'<circle cx="{ax1}" cy="{ay}" r="3" fill="{T.primary}">'
                f'<animate attributeName="cx" values="{ax1};{ax2}" dur="1.8s" begin="{i * 0.35:.2f}s" repeatCount="indefinite"/></circle>'
            )

    c.save("qhealthsecure-pipeline.svg", bottom=0)


def milestones():
    c = Card(1000, 290, "Milestones Timeline")
    c.sky(80, 120)
    c.text(42, 54, "Milestones", HEAD, 30, track=-0.5)
    c.label(42, 76, "2025 — 2026 · HACKATHONS, RESEARCH & ENGINEERING", 10.5)

    items = (
        ("Mar 2025", "1st Place", "Thapar · Road Guardian", False),
        ("Oct 2025", "2nd Place", "SUSTAINATHON · TriNetra-AI", False),
        ("2025", "Top 40 / 1,500+", "Paranox 2.0 Team Lead", False),
        ("May 2026", "HSHEC Deploy", "Govt. of Haryana Portals", False),
        ("2026", "BIRAC E-YUVA", "Q-HealthSecure Innovator", True),
        ("Sept 2026", "Hanku.ai", "Full-Stack & Service Eng.", True),
    )

    line_y = 176
    x1, x2 = 104, 896
    step = (x2 - x1) / (len(items) - 1)
    span = x2 - x1

    # Animated horizontal timeline path drawing left-to-right.
    c.add(
        f'<line x1="{x1}" y1="{line_y}" x2="{x2}" y2="{line_y}" '
        f'stroke="{T.ink}" stroke-opacity="0.22" stroke-width="2.5" stroke-linecap="round"/>'
    )
    c.add(
        f'<line x1="{x1}" y1="{line_y}" x2="{x2}" y2="{line_y}" '
        f'stroke="{T.primary}" stroke-width="2.8" stroke-linecap="round" '
        f'stroke-dasharray="{span:.0f}" stroke-dashoffset="{span:.0f}">'
        f'<animate attributeName="stroke-dashoffset" from="{span:.0f}" to="0" dur="1.8s" fill="freeze"/></line>'
    )

    card_w, card_h = 152, 66
    for i, (when, title, sub, highlight) in enumerate(items):
        cx = x1 + i * step
        above = (i % 2 == 0)
        cy = (line_y - 22 - card_h) if above else (line_y + 22)
        rx = max(18, min(1000 - 18 - card_w, cx - card_w / 2))

        # Stem connector
        stem_y1 = cy + card_h if above else line_y
        stem_y2 = line_y if above else cy
        c.add(f'<line x1="{cx:.1f}" y1="{stem_y1}" x2="{cx:.1f}" y2="{stem_y2}" stroke="{T.ink}" stroke-opacity="0.45" stroke-width="1.4" stroke-dasharray="3 3"/>')

        # Card
        if highlight:
            c.solid(rx, cy, card_w, card_h, 12)
            fg = T.on_solid
        else:
            c.glass(rx, cy, card_w, card_h, 12)
            fg = T.ink

        c.label(rx + 12, cy + 19, when, 9.2, fg)
        c.text(rx + 12, cy + 38, title, BODYM, 12.2, fg)
        c.text(rx + 12, cy + 54, sub, BODY, 9.8, fg)

        # Node dot with tooltip and subtle pulse
        dot_fill = T.green if i == len(items) - 1 else (T.primary if highlight else T.solid)
        tip = f"{when}: {title} — {sub}".replace("&", "&amp;")
        c.add(
            f'<g><title>{tip}</title>'
            f'<circle cx="{cx:.1f}" cy="{line_y}" r="7" fill="{dot_fill}" stroke="{T.ink}" stroke-width="2">'
            f'<animate attributeName="r" values="6;8;6" dur="3s" begin="{i * 0.3:.2f}s" repeatCount="indefinite"/></circle></g>'
        )

    c.save("milestones.svg")


def leadership():
    c = Card(1000, 224, "Leadership and Impact")
    c.sky(160, 60)
    c.text(42, 46, "Leadership & impact", HEAD, 28, track=-0.4)
    c.label(42, 66, "COMMUNITY · HACKATHONS · COLLABORATION", 10)

    cards = (
        (
            "PRESIDENT",
            "Aignite",
            "Centre of Excellence in AI",
            "Leading large-scale college events, hackathons, and technical initiatives.",
            True,
        ),
        (
            "TEAM LEAD · PARANOX 2.0",
            "Top 40",
            "1,500+ projects · 20,000+ builders",
            "Guided team to national finals through planning and technical execution.",
            False,
        ),
        (
            "ACTIVE MEMBER",
            "SICT",
            "Student Industry Connect Team",
            "Bridging academia and industry through collaboration and outreach.",
            False,
        ),
    )

    cw, ch, gap = 296, 122, 14
    sx, sy = 42, 82
    for i, (badge, title, sub, desc, is_solid) in enumerate(cards):
        x = sx + i * (cw + gap)
        if is_solid:
            c.solid(x, sy, cw, ch, 14)
            fg = T.on_solid
            c.add(
                f'<circle cx="{x + cw - 18}" cy="{sy + 20}" r="4" fill="{T.green}">'
                f'<animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/></circle>'
            )
        else:
            c.glass(x, sy, cw, ch, 14)
            fg = T.ink

        c.label(x + 18, sy + 24, badge, 9.2, fg)
        c.text(x + 18, sy + 52, title, HEAD, 24, fg, track=-0.4)
        c.text(x + 18, sy + 72, sub, BODYM, 11.8, fg)
        for j, line in enumerate(wrap(desc, BODY, 11.2, cw - 36)[:2]):
            c.text(x + 18, sy + 92 + j * 15, line, BODY, 11.2, fg)

    c.save("leadership.svg")


def weekly(days):
    c = Card(1000, 250, "Weekly Activity")
    c.sky(100, 200)
    c.text(42, 60, "Weekly activity", HEAD, 32, track=-0.5)
    c.label(42, 84, "CONTRIBUTIONS BY DAY OF WEEK", 11.5)

    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    totals = [0] * 7
    for d, cnt, _ in days:
        totals[d.weekday()] += cnt
    peak = max(totals) or 1

    bar_w, gap = 92, 34
    start_x = 42
    base_y, max_h = 200, 88

    for i, (name, val) in enumerate(zip(names, totals)):
        x = start_x + i * (bar_w + gap)
        h = max(8, round((val / peak) * max_h))
        y = base_y - h
        fill = T.solid if val == peak and val > 0 else T.levels[2]
        c.rect(x, y, bar_w, h, fill, 8)
        c.text(x + bar_w / 2, y - 8, str(val), MONOB, 12, anchor="middle")
        c.text(x + bar_w / 2, base_y + 24, name, BODYM, 13, anchor="middle")

    c.save("weekly-activity.svg")


def footer():
    c = Card(1000, 160, "Footer")
    c.sky(180, 140)
    c.glass(0, 0, c.w, c.h, 18)
    mid = c.w / 2
    c.text(mid, 48, "Thanks for exploring my work.", HAND, 30, anchor="middle")
    c.text(mid, 88, "RUDRAKSH SACHDEVA", HEAD, 24, anchor="middle", track=1.5)
    c.label(mid - width("FULL-STACK ENGINEERING · AI/ML · SYSTEM DESIGN", MONOB, 11.5, 1.1) / 2, 116,
            "Full-Stack Engineering · AI/ML · System Design", 11.5)
    c.save("footer.svg")


def languages_mix(languages):
    c = Card(492, 232, "Language Mix")
    c.sky(40, 180)
    c.text(42, 56, "Language mix", HEAD, 28, track=-0.4)
    c.label(42, 78, "NON-FORK PUBLIC REPOS", 10.5)

    swatches = [T.solid, T.levels[4], T.levels[3], T.levels[2], T.levels[1], T.primary]
    total = sum(sz for _, sz in languages)

    bx, by, bw, bh = 42, 98, 408, 22
    c.add(f'<clipPath id="lang-bar-clip"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="11"/></clipPath>')
    c.rect(bx, by, bw, bh, T.empty, 11, f'fill-opacity="{T.empty_opacity}"')

    if total > 0:
        top = list(languages[:5])
        rest = sum(sz for _, sz in languages[5:])
        if rest > 0:
            top.append(("Other", rest))

        seg_group = []
        cursor = bx
        for i, (name, sz) in enumerate(top):
            seg_w = (sz / total) * bw
            col = swatches[i % len(swatches)]
            pct = (sz / total) * 100
            safe_name = name.replace("&", "&amp;")
            seg_group.append(
                f'<g><title>{safe_name}: {pct:.1f}%</title>'
                f'<rect x="{cursor:.2f}" y="{by}" width="{seg_w + 0.5:.2f}" height="{bh}" fill="{col}">'
                f'<animate attributeName="width" from="0" to="{seg_w + 0.5:.2f}" dur="1.1s" fill="freeze"/></rect></g>'
            )
            cursor += seg_w
        c.add(f'<g clip-path="url(#lang-bar-clip)">{"".join(seg_group)}</g>')

        # 2-column legend (up to 6 entries)
        for i, (name, sz) in enumerate(top):
            col_i = i % 2
            row_i = i // 2
            lx = 42 + col_i * 212
            ly = 148 + row_i * 28
            pct = (sz / total) * 100
            col = swatches[i % len(swatches)]
            c.rect(lx, ly - 10, 11, 11, col, 3)
            c.text(lx + 19, ly, name, BODYM, 13)
            c.text(lx + 194, ly, f"{pct:.1f}%", MONOB, 11.5, anchor="end")
    else:
        c.text(42, 162, "Populates live via GitHub Actions Redraw.", BODY, 14)

    c.save_half("languages-mix.svg", side=0)


def streak_rhythm(days):
    c = Card(492, 232, "Streak and Rhythm")
    c.sky(504, 180)
    c.text(42, 56, "Streak", HEAD, 28, track=-0.4)
    c.label(42, 78, "CONTRIBUTION RHYTHM · 365D", 10.5)

    # Compute current streak, longest streak, and active days from live calendar.
    longest = 0
    running = 0
    active = 0
    for _, cnt, _ in days:
        if cnt > 0:
            active += 1
            running += 1
            if running > longest:
                longest = running
        else:
            running = 0

    current = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx][1] == 0:
        idx -= 1
    while idx >= 0 and days[idx][1] > 0:
        current += 1
        idx -= 1

    pct_active = (active / len(days) * 100) if days else 0.0

    # Left featured tile: Current streak
    c.solid(42, 100, 198, 104, 14)
    c.label(58, 124, "Current", 10.5, T.on_solid)
    c.text(58, 168, f"{current}", HEAD, 42, T.on_solid, track=-1)
    c.text(58, 190, "consecutive days", BODY, 12, T.on_solid)

    # Right stacked glass tiles: Longest & Active days
    c.glass(254, 100, 196, 46, 12)
    c.label(270, 119, "Longest", 9.5)
    c.text(434, 130, f"{longest}d", HEAD, 22, anchor="end", track=-0.5)

    c.glass(254, 158, 196, 46, 12)
    c.label(270, 177, "Active days", 9.5)
    c.text(434, 188, f"{active} ({pct_active:.0f}%)", BODYM, 15.5, anchor="end")

    c.save_half("streak-rhythm.svg", side=1)


def now_activity(latest_commit):
    c = Card(492, 268, "Now and Latest Commit")
    c.sky(120, 40)

    # Top badge + animated equalizer indicator
    bw = width("NOW · BUILDING", MONOB, 10, 1.0) + 38
    c.glass(42, 30, bw, 26, 13)
    c.add(
        f'<circle cx="56" cy="43" r="4" fill="{T.green}">'
        f'<animate attributeName="opacity" values="1;0.3;1" dur="2.2s" repeatCount="indefinite"/></circle>'
    )
    c.label(67, 46.5, "Now · Building", 10)

    # Minimal animated equalizer bars on the right
    for i, (bh, dur) in enumerate(((14, 1.1), (20, 0.8), (11, 1.3), (17, 0.95))):
        ex = 426 + i * 7
        c.add(
            f'<rect x="{ex}" y="{50 - bh}" width="4" height="{bh}" rx="2" fill="{T.primary}">'
            f'<animate attributeName="height" values="{bh};{max(5, bh - 9)};{bh}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{50 - bh};{50 - max(5, bh - 9)};{50 - bh}" dur="{dur}s" repeatCount="indefinite"/></rect>'
        )

    c.text(42, 92, "Hanku.ai & Labs", HEAD, 28, track=-0.4)
    c.text(42, 118, "PromptFence · Q-HealthSecure · LMS systems", BODY, 13.5)

    # Bottom glass card: Live Latest Commit
    c.glass(42, 144, 408, 92, 14)
    c.label(58, 168, "Latest Public Commit", 9.8)

    if latest_commit:
        repo = latest_commit["repo"]
        msg = latest_commit["message"]
        if len(msg) > 46:
            msg = msg[:43] + "..."
        dt = latest_commit["date"]
        c.text(58, 194, repo, BODYM, 14.5)
        c.text(432, 194, dt, MONOB, 10.5, anchor="end")
        c.text(58, 217, msg, BODY, 12.2)
    else:
        c.text(58, 194, "Synced via GitHub Actions", BODYM, 14)
        c.text(58, 217, "Updates automatically on every Redraw run.", BODY, 12)

    c.save_half("now-activity.svg", side=0)


def coding_radar():
    c = Card(492, 268, "Engineering Radar")
    c.sky(520, 40)
    c.text(42, 48, "Focus radar", HEAD, 26, track=-0.4)
    c.label(42, 68, "CORE ENGINEERING DOMAINS", 9.8)

    # Polar hexagon radar centered on the right-middle
    cx, cy, max_r = 256, 158, 72
    axes = (
        ("AI / ML", 0.92),
        ("Full-Stack", 0.90),
        ("Backend", 0.85),
        ("Security", 0.72),
        ("Research", 0.88),
        ("IoT", 0.62),
    )
    n = len(axes)

    def pt(idx, frac):
        ang = -math.pi / 2 + idx * (2 * math.pi / n)
        return cx + math.cos(ang) * max_r * frac, cy + math.sin(ang) * max_r * frac

    # Concentric grid hexagons
    for ring_f in (0.33, 0.66, 1.0):
        pts = " ".join(f"{pt(i, ring_f)[0]:.1f},{pt(i, ring_f)[1]:.1f}" for i in range(n))
        c.add(f'<polygon points="{pts}" fill="none" stroke="{T.ink}" stroke-opacity="0.2" stroke-width="1.2"/>')

    # Radial spokes
    for i in range(n):
        px, py = pt(i, 1.0)
        c.add(f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{T.ink}" stroke-opacity="0.18" stroke-width="1"/>')

    # Rotating radar sweep beam
    sx, sy = pt(0, 1.0)
    c.add(
        f'<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="8s" repeatCount="indefinite"/>'
        f'<line x1="{cx}" y1="{cy}" x2="{sx:.1f}" y2="{sy:.1f}" stroke="{T.primary}" stroke-width="2" stroke-opacity="0.75"/></g>'
    )

    # Filled domain polygon
    poly_pts = " ".join(f"{pt(i, f)[0]:.1f},{pt(i, f)[1]:.1f}" for i, (_, f) in enumerate(axes))
    c.add(f'<polygon points="{poly_pts}" fill="{T.levels[2]}" fill-opacity="0.34" stroke="{T.primary}" stroke-width="2.2" stroke-linejoin="round"/>')

    # Vertex dots + tooltips + outer labels
    for i, (name, frac) in enumerate(axes):
        vx, vy = pt(i, frac)
        lx, ly = pt(i, 1.24)
        anchor = "middle"
        if lx < cx - 12:
            anchor = "end"
        elif lx > cx + 12:
            anchor = "start"
        tip = f"{name}: core focus area".replace("&", "&amp;")
        c.add(
            f'<g><title>{tip}</title>'
            f'<circle cx="{vx:.1f}" cy="{vy:.1f}" r="4.5" fill="{T.solid}" stroke="{T.ink}" stroke-width="1.6">'
            f'<animate attributeName="r" values="4;5.8;4" dur="3s" begin="{i * 0.35:.2f}s" repeatCount="indefinite"/></circle></g>'
        )
        c.text(lx, ly + 4, name, MONOB, 10.5, anchor=anchor)

    c.save_half("coding-radar.svg", side=1)


def main():
    global T
    days, languages, latest_commit = fetch()
    for T in (LIGHT, DARK):
        draw(days, languages, latest_commit)


if __name__ == "__main__":
    main()
