"""Generate the Current Focus engineering dashboard SVG."""

from __future__ import annotations

import html
import sys
import textwrap
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config

ICONS = {
    "layers": '<path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    "cpu": '<rect x="5" y="5" width="14" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><rect x="9" y="9" width="6" height="6" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
    "server": '<rect x="3" y="3" width="18" height="7" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><rect x="3" y="14" width="18" height="7" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="7" cy="6.5" r="1" fill="currentColor"/><circle cx="7" cy="17.5" r="1" fill="currentColor"/>',
    "terminal": '<polyline points="4 17 10 11 4 5" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/><line x1="12" y1="19" x2="20" y2="19" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>',
}


def build_current_focus_svg() -> str:
    p = config.PALETTE
    cards = config.FOCUS_CARDS
    exploring = config.CURRENTLY_EXPLORING

    card_svgs = []
    card_w, card_h = 548, 138
    gap_x, gap_y = 24, 18
    start_x, start_y = 30, 66

    for idx, card in enumerate(cards[:4]):
        col = idx % 2
        row = idx // 2
        x = start_x + col * (card_w + gap_x)
        y = start_y + row * (card_h + gap_y)
        accent = p[card["accent"]]
        icon_svg = ICONS.get(card["icon"], ICONS["layers"])
        title = html.escape(card["title"])
        lines = textwrap.wrap(card["description"], width=62)[:2]
        desc_line1 = html.escape(lines[0]) if len(lines) > 0 else ""
        desc_line2 = html.escape(lines[1]) if len(lines) > 1 else ""

        tech_pills = []
        tx = 20
        for tech in card["technologies"]:
            t_esc = html.escape(tech)
            pw = max(56, len(tech) * 7.6 + 18)
            tech_pills.append(
                f'<rect x="{tx}" y="102" width="{pw:.0f}" height="22" rx="5" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1"/>'
                f'<text x="{tx + pw / 2:.1f}" y="116.5" text-anchor="middle" class="mono pill">{t_esc}</text>'
            )
            tx += pw + 8
        pills_block = "\n    ".join(tech_pills)

        card_svgs.append(
            f"""  <g transform="translate({x}, {y})">
    <rect width="{card_w}" height="{card_h}" rx="11" fill="{p['secondary']}" stroke="{p['border']}" stroke-width="1.2"/>
    <rect x="0" y="0" width="{card_w}" height="2.5" rx="1.25" fill="{accent}" opacity="0.85">
      <animate attributeName="opacity" values="0.55;0.95;0.55" dur="4s" repeatCount="indefinite"/>
    </rect>
    <g transform="translate(20, 18) scale(0.92)" color="{accent}">
      {icon_svg}
    </g>
    <text x="52" y="34" class="sans card-title">{title}</text>
    <circle cx="{card_w - 22}" cy="29" r="3.5" fill="{accent}">
      <animate attributeName="opacity" values="1;0.35;1" dur="3s" repeatCount="indefinite"/>
    </circle>
    <text x="20" y="62" class="sans card-desc">{desc_line1}</text>
    <text x="20" y="80" class="sans card-desc">{desc_line2}</text>
    {pills_block}
  </g>"""
        )

    cards_block = "\n".join(card_svgs)

    # Currently Exploring bar
    exp_pills = []
    ex = 215
    for topic in exploring[:4]:
        t_esc = html.escape(topic)
        pw = len(topic) * 6.9 + 22
        exp_pills.append(
            f'<rect x="{ex:.0f}" y="380" width="{pw:.0f}" height="26" rx="6" fill="{p["secondary"]}" stroke="{p["border"]}" stroke-width="1"/>'
            f'<circle cx="{ex + 11:.0f}" cy="393" r="2.5" fill="{p["secondary_accent"]}"/>'
            f'<text x="{ex + 20:.0f}" y="397" class="mono exp-text">{t_esc}</text>'
        )
        ex += pw + 12
    exp_block = "\n  ".join(exp_pills)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 426" width="100%" height="426" role="img" aria-label="Current Focus Dashboard">
  <defs>
    <linearGradient id="cf-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['primary']}"/>
      <stop offset="100%" stop-color="{p['secondary_accent']}"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
      .header {{ font-size: 15px; font-weight: 700; fill: {p['text']}; letter-spacing: 1.2px; }}
      .meta {{ font-size: 11.5px; fill: {p['muted']}; }}
      .card-title {{ font-size: 15px; font-weight: 700; fill: {p['text']}; }}
      .card-desc {{ font-size: 12.5px; fill: {p['muted']}; }}
      .pill {{ font-size: 11px; fill: {p['text']}; font-weight: 600; }}
      .exp-lbl {{ font-size: 11.5px; font-weight: 700; fill: url(#cf-grad); letter-spacing: 1.3px; }}
      .exp-text {{ font-size: 11.5px; fill: {p['text']}; }}
    </style>
  </defs>

  <rect width="1180" height="426" rx="14" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.5"/>
  <text x="30" y="38" class="mono header">ENGINEERING DASHBOARD // CURRENT FOCUS</text>
  <text x="1150" y="38" text-anchor="end" class="mono meta">Active Engineering Domains</text>
  <line x1="30" y1="50" x2="1150" y2="50" stroke="{p['border']}" stroke-width="1"/>

{cards_block}

  <line x1="30" y1="364" x2="1150" y2="364" stroke="{p['border']}" stroke-width="1"/>
  <text x="30" y="397" class="mono exp-lbl">CURRENTLY EXPLORING</text>
  {exp_block}
</svg>
"""


def main() -> int:
    config.ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out = config.ASSETS_DIR / "current-focus.svg"
    out.write_text(build_current_focus_svg(), encoding="utf-8")
    print(f"Generated {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
