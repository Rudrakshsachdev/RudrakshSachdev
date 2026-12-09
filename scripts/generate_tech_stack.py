"""Generate authentic brand-icon Tech Stack SVGs using cached Simple Icons."""

from __future__ import annotations

import html
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config
from scripts.icon_manager import extract_inner_svg, fetch_icon_svg


def _render_card(
    x: float,
    y: float,
    w: float,
    h: float,
    name: str,
    color: str,
    viewbox: str,
    inner_svg: str,
) -> str:
    p = config.PALETTE
    safe_name = html.escape(name)
    return f"""  <g transform="translate({x:.0f}, {y:.0f})">
    <rect width="{w:.0f}" height="{h:.0f}" rx="9" fill="{p['secondary']}" stroke="{p['border']}" stroke-width="1.1"/>
    <rect x="0" y="10" width="3" height="{h - 20:.0f}" rx="1.5" fill="{color}"/>
    <svg x="14" y="13" width="22" height="22" viewBox="{viewbox}" fill="{color}">
      {inner_svg}
    </svg>
    <text x="46" y="29" class="sans tech-name">{safe_name}</text>
  </g>"""


def build_category_svg(category: str, group: dict) -> str:
    """Build a compact horizontal SVG row for a single technology category."""
    p = config.PALETTE
    items = group["items"]
    card_w, card_h = 176, 48
    gap = 14
    cols = 6
    rows = (len(items) + cols - 1) // cols
    width = 1180
    height = 24 + rows * (card_h + gap) - gap + 24

    cards = []
    for idx, item in enumerate(items):
        col = idx % cols
        row = idx // cols
        x = 18 + col * (card_w + gap)
        y = 18 + row * (card_h + gap)
        raw_svg = fetch_icon_svg(category, item["slug"])
        if raw_svg:
            vb, inner = extract_inner_svg(raw_svg)
        else:
            vb, inner = "0 0 24 24", '<circle cx="12" cy="12" r="8"/>'
        cards.append(_render_card(x, y, card_w, card_h, item["name"], item["color"], vb, inner))

    cards_block = "\n".join(cards)
    label = html.escape(group["label"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="{height}" role="img" aria-label="{label}">
  <defs>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
      .tech-name {{ font-size: 13px; font-weight: 600; fill: {p['text']}; }}
    </style>
  </defs>
  <rect width="{width}" height="{height}" rx="12" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.2"/>
{cards_block}
</svg>
"""


def build_overview_svg() -> str:
    """Build a unified Tech Stack overview SVG across all categories."""
    p = config.PALETTE
    width = 1180
    card_w, card_h = 176, 46
    gap_x = 14
    y_cursor = 64
    sections = []

    for category, group in config.TECH_STACK.items():
        label = html.escape(group["label"].upper())
        sections.append(
            f'  <circle cx="34" cy="{y_cursor - 5}" r="3.5" fill="{p["secondary_accent"]}">'
            f'<animate attributeName="opacity" values="1;0.4;1" dur="3.5s" repeatCount="indefinite"/></circle>'
        )
        sections.append(f'  <text x="46" y="{y_cursor}" class="mono cat-lbl">{label}</text>')
        y_cursor += 14

        for idx, item in enumerate(group["items"]):
            col = idx % 6
            x = 30 + col * (card_w + gap_x)
            raw_svg = fetch_icon_svg(category, item["slug"])
            vb, inner = extract_inner_svg(raw_svg) if raw_svg else ("0 0 24 24", '<circle cx="12" cy="12" r="8"/>')
            sections.append(_render_card(x, y_cursor, card_w, card_h, item["name"], item["color"], vb, inner))

        y_cursor += card_h + 28

    height = y_cursor + 6
    body = "\n".join(sections)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="{height}" role="img" aria-label="Technology Ecosystem Overview">
  <defs>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
      .header {{ font-size: 15px; font-weight: 700; fill: {p['text']}; letter-spacing: 1.2px; }}
      .meta {{ font-size: 11.5px; fill: {p['muted']}; }}
      .cat-lbl {{ font-size: 11.5px; font-weight: 700; fill: {p['primary']}; letter-spacing: 1.2px; }}
      .tech-name {{ font-size: 13px; font-weight: 600; fill: {p['text']}; }}
    </style>
  </defs>
  <rect width="{width}" height="{height}" rx="14" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.5"/>
  <text x="30" y="36" class="mono header">TECHNOLOGY ECOSYSTEM // VERIFIED STACK</text>
  <text x="1150" y="36" text-anchor="end" class="mono meta">Icons: Simple Icons</text>
  <line x1="30" y1="48" x2="1150" y2="48" stroke="{p['border']}" stroke-width="1"/>
{body}
</svg>
"""


def main() -> int:
    config.ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    config.TECH_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    overview_out = config.ASSETS_DIR / "tech-stack.svg"
    overview_out.write_text(build_overview_svg(), encoding="utf-8")

    for category, group in config.TECH_STACK.items():
        cat_out = config.TECH_ASSETS_DIR / f"{category}.svg"
        cat_out.write_text(build_category_svg(category, group), encoding="utf-8")

    print(f"Generated {overview_out} and {len(config.TECH_STACK)} category SVGs in {config.TECH_ASSETS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
