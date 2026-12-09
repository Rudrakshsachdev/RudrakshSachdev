"""Generate custom SVG language distribution donut chart from non-fork repos."""

from __future__ import annotations

import html
import json
import math
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config

LANG_COLORS = [
    "#38BDF8",
    "#2DD4BF",
    "#818CF8",
    "#F472B6",
    "#FBBF24",
    "#34D399",
    "#94A3B8",
]


def build_languages_svg(data: dict) -> str:
    p = config.PALETTE
    langs: dict[str, int] = data.get("languages") or {}
    total_bytes = sum(langs.values()) or 1

    top_items = list(langs.items())[:6]
    other_bytes = sum(v for _, v in list(langs.items())[6:])
    if other_bytes > 0:
        top_items.append(("Other", other_bytes))

    cx, cy, r = 190, 175, 86
    circumference = 2 * math.pi * r
    offset = 0.0

    arcs = []
    legend = []
    for idx, (name, byte_count) in enumerate(top_items):
        pct = (byte_count / total_bytes) * 100
        seg_len = (byte_count / total_bytes) * circumference
        color = LANG_COLORS[idx % len(LANG_COLORS)]
        arcs.append(
            f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" '
            f'stroke-width="26" stroke-dasharray="{seg_len:.2f} {circumference:.2f}" '
            f'stroke-dashoffset="-{offset:.2f}" transform="rotate(-90 {cx} {cy})"/>'
        )
        offset += seg_len

        ly = 95 + idx * 32
        safe_name = html.escape(name)
        legend.append(
            f"""  <g transform="translate(360, {ly})">
    <rect width="12" height="12" rx="3" fill="{color}"/>
    <text x="22" y="11" class="mono lang-name">{safe_name}</text>
    <text x="240" y="11" text-anchor="end" class="mono lang-pct">{pct:.1f}%</text>
  </g>"""
        )

    arcs_block = "\n".join(arcs)
    legend_block = "\n".join(legend)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 320" width="100%" height="320" role="img" aria-label="Language Distribution">
  <defs>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .title {{ font-size: 16px; font-weight: 700; fill: {p['text']}; letter-spacing: 1px; }}
      .meta {{ font-size: 11px; fill: {p['muted']}; }}
      .lang-name {{ font-size: 13px; fill: {p['text']}; font-weight: 600; }}
      .lang-pct {{ font-size: 13px; fill: {p['muted']}; }}
      .center-num {{ font-size: 22px; font-weight: 800; fill: {p['text']}; }}
    </style>
  </defs>

  <rect width="680" height="320" rx="14" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.5"/>
  <text x="28" y="38" class="mono title">LANGUAGE ANALYTICS</text>
  <text x="652" y="38" text-anchor="end" class="mono meta">Excludes forks &amp; profile repo</text>
  <line x1="28" y1="50" x2="652" y2="50" stroke="{p['border']}" stroke-width="1"/>

  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{p['secondary']}" stroke-width="26"/>
{arcs_block}
  <text x="{cx}" y="{cy + 4}" text-anchor="middle" class="mono center-num">{len(langs)}</text>
  <text x="{cx}" y="{cy + 22}" text-anchor="middle" class="mono meta">languages</text>

{legend_block}
</svg>
"""


def main() -> int:
    if not config.STATS_FILE.exists():
        print(f"Missing {config.STATS_FILE}. Run fetch_github_data.py first.", file=sys.stderr)
        return 1
    data = json.loads(config.STATS_FILE.read_text(encoding="utf-8"))
    config.ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out = config.ASSETS_DIR / "languages.svg"
    out.write_text(build_languages_svg(data), encoding="utf-8")
    print(f"Generated {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
