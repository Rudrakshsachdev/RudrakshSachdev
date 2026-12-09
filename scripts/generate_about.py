"""Generate modular SVG assets for the interactive About Me section."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config


def _svg_defs() -> str:
    p = config.PALETTE
    return f"""  <defs>
    <linearGradient id="accent-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['primary']}"/>
      <stop offset="100%" stop-color="{p['secondary_accent']}"/>
    </linearGradient>
    <pattern id="term-grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{p['border']}" stroke-width="0.5" stroke-opacity="0.35"/>
    </pattern>
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="4" y2="0" stroke="#000000" stroke-width="1" stroke-opacity="0.14"/>
    </pattern>
    <filter id="glow" x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>"""


def build_terminal_svg() -> str:
    """Generate an animated, macOS-styled interactive developer terminal SVG."""
    p = config.PALETTE
    dev = config.DEVELOPER
    name = html.escape(dev["name"])
    role = html.escape(dev["role"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 355" width="100%" height="355" role="img" aria-label="Interactive Developer Terminal">
{_svg_defs()}
  <style>
    .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
    .title {{ font-size: 12px; fill: {p['muted']}; }}
    .cmd {{ font-size: 13.5px; font-weight: 700; fill: {p['primary']}; }}
    .prompt {{ font-size: 13.5px; font-weight: 700; fill: {p['secondary_accent']}; }}
    .out {{ font-size: 13px; fill: {p['text']}; }}
    .muted {{ font-size: 13px; fill: {p['muted']}; }}
    .tag {{ font-size: 12px; font-weight: 600; fill: {p['secondary_accent']}; }}
    .cursor {{ fill: {p['primary']}; animation: blink 1s step-end infinite; }}
    .b1 {{ opacity: 0; animation: fadeIn 0.5s ease forwards 0.2s; }}
    .b2 {{ opacity: 0; animation: fadeIn 0.5s ease forwards 0.9s; }}
    .b3 {{ opacity: 0; animation: fadeIn 0.5s ease forwards 1.6s; }}
    .b4 {{ opacity: 0; animation: fadeIn 0.5s ease forwards 2.3s; }}
    .b5 {{ opacity: 0; animation: fadeIn 0.4s ease forwards 2.9s; }}
    @keyframes fadeIn {{ to {{ opacity: 1; }} }}
    @keyframes blink {{ 0%, 50% {{ opacity: 1; }} 51%, 100% {{ opacity: 0; }} }}
  </style>

  <!-- Terminal Frame -->
  <rect width="1180" height="355" rx="12" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.5"/>
  <rect width="1180" height="355" rx="12" fill="url(#term-grid)"/>
  <rect width="1180" height="355" rx="12" fill="url(#scanlines)"/>
  <rect x="1" y="1" width="1178" height="2" rx="1" fill="url(#accent-grad)" opacity="0.65"/>

  <!-- macOS Title Bar -->
  <rect x="1" y="2" width="1178" height="36" rx="11" fill="{p['secondary']}"/>
  <line x1="1" y1="38" x2="1179" y2="38" stroke="{p['border']}" stroke-width="1"/>
  <circle cx="24" cy="20" r="5.5" fill="#EF4444"/>
  <circle cx="44" cy="20" r="5.5" fill="#F59E0B"/>
  <circle cx="64" cy="20" r="5.5" fill="#10B981"/>
  <text x="590" y="24" text-anchor="middle" class="mono title">rudraksh@dev: ~/about-me — zsh</text>

  <!-- Left Column: whoami + about.txt -->
  <g class="b1" transform="translate(28, 66)">
    <text x="0" y="0" class="mono prompt">$</text>
    <text x="16" y="0" class="mono cmd">whoami</text>
    <text x="0" y="24" class="mono out" font-weight="700">{name}</text>
    <text x="0" y="44" class="mono muted">Full-Stack &amp; AI/ML Engineer</text>
  </g>

  <g class="b2" transform="translate(28, 152)">
    <text x="0" y="0" class="mono prompt">$</text>
    <text x="16" y="0" class="mono cmd">cat about.txt</text>
    <text x="0" y="24" class="mono out">Building scalable applications.</text>
    <text x="0" y="44" class="mono out">Exploring intelligent systems.</text>
    <text x="0" y="64" class="mono out">Engineering practical solutions.</text>
  </g>

  <!-- Divider -->
  <line x1="575" y1="54" x2="575" y2="305" stroke="{p['border']}" stroke-width="1" stroke-dasharray="4 4"/>

  <!-- Right Column: current_role + interests -->
  <g class="b3" transform="translate(605, 66)">
    <text x="0" y="0" class="mono prompt">$</text>
    <text x="16" y="0" class="mono cmd">current_role</text>
    <text x="0" y="24" class="mono out" font-weight="700">{role}</text>
    <text x="0" y="44" class="mono muted">Production LMS &amp; scalable web services</text>
  </g>

  <g class="b4" transform="translate(605, 152)">
    <text x="0" y="0" class="mono prompt">$</text>
    <text x="16" y="0" class="mono cmd">interests</text>
    <text x="0" y="26" class="mono tag">&#9656; Artificial Intelligence &amp; Machine Learning</text>
    <text x="0" y="48" class="mono tag">&#9656; Backend Engineering &amp; System Design</text>
    <text x="0" y="70" class="mono tag">&#9656; Full-Stack Development</text>
    <text x="0" y="92" class="mono tag">&#9656; Research &amp; Automation</text>
  </g>

  <!-- Bottom Active Prompt -->
  <g class="b5" transform="translate(28, 326)">
    <text x="0" y="0" class="mono prompt">$</text>
    <text x="16" y="0" class="mono muted">ready_for_engineering_challenges</text>
    <rect x="290" y="-12" width="8" height="16" rx="1" class="cursor"/>
  </g>
</svg>
"""


def build_profile_cards_svg() -> str:
    """Generate 4 compact developer identity cards with custom inline SVG icons."""
    p = config.PALETTE
    dev = config.DEVELOPER

    cards = [
        {
            "title": "CURRENTLY BUILDING",
            "body": "Full-stack applications and intelligent software systems.",
            "accent": p["primary"],
            "icon": '<path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
        },
        {
            "title": "CURRENTLY EXPLORING",
            "body": "AI/ML, backend architecture, and system design.",
            "accent": p["secondary_accent"],
            "icon": '<circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 3v18M3 12h18" fill="none" stroke="currentColor" stroke-width="1.5" stroke-opacity="0.7"/>',
        },
        {
            "title": "PROFESSIONAL EXPERIENCE",
            "body": html.escape(dev["role"]) + ".",
            "accent": p["primary"],
            "icon": '<rect x="3" y="7" width="18" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" fill="none" stroke="currentColor" stroke-width="1.8"/>',
        },
        {
            "title": "EDUCATION",
            "body": "B.Tech CSE — AI &amp; ML, IILM University.",
            "accent": p["secondary_accent"],
            "icon": '<path d="M22 10L12 5 2 10l10 5 10-5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M6 12v5c0 1.7 2.7 3 6 3s6-1.3 6-3v-5" fill="none" stroke="currentColor" stroke-width="1.8"/>',
        },
    ]

    rendered = []
    card_w, card_h = 574, 88
    gap_x, gap_y = 32, 18
    for idx, c in enumerate(cards):
        col = idx % 2
        row = idx // 2
        x = col * (card_w + gap_x)
        y = row * (card_h + gap_y)
        rendered.append(
            f"""  <g transform="translate({x}, {y})">
    <rect width="{card_w}" height="{card_h}" rx="10" fill="{p['secondary']}" stroke="{p['border']}" stroke-width="1.2"/>
    <rect x="0" y="16" width="3.5" height="56" rx="1.75" fill="{c['accent']}"/>
    <g transform="translate(20, 22) scale(0.95)" color="{c['accent']}">
      {c['icon']}
    </g>
    <text x="56" y="34" class="mono card-title" fill="{c['accent']}">{c['title']}</text>
    <text x="56" y="60" class="sans card-body">{c['body']}</text>
  </g>"""
        )

    cards_block = "\n".join(rendered)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 194" width="100%" height="194" role="img" aria-label="Developer Identity Cards">
  <defs>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
      .card-title {{ font-size: 11.5px; font-weight: 700; letter-spacing: 1.3px; }}
      .card-body {{ font-size: 14px; fill: {p['text']}; font-weight: 500; }}
    </style>
  </defs>
{cards_block}
</svg>
"""


def build_status_svg(data: dict) -> str:
    """Generate a dynamic developer status bar from cached GitHub statistics."""
    p = config.PALETTE
    dev = config.DEVELOPER
    profile = data.get("profile", {})
    repos = profile.get("public_repos", 0)
    stars = profile.get("total_stars", 0)
    updated = (data.get("generated_at") or "")[:10]
    role = html.escape(dev["role"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 76" width="100%" height="76" role="img" aria-label="Developer Status">
  <defs>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .lbl {{ font-size: 11px; fill: {p['muted']}; letter-spacing: 1px; }}
      .val {{ font-size: 13px; fill: {p['text']}; font-weight: 600; }}
      .accent {{ font-size: 13px; fill: {p['secondary_accent']}; font-weight: 700; }}
    </style>
  </defs>
  <rect width="1180" height="76" rx="10" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.2"/>
  <circle cx="28" cy="38" r="5" fill="{p['secondary_accent']}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.4s" repeatCount="indefinite"/>
  </circle>
  <text x="44" y="31" class="mono lbl">ACTIVE ROLE</text>
  <text x="44" y="51" class="mono val">{role}</text>

  <line x1="480" y1="18" x2="480" y2="58" stroke="{p['border']}" stroke-width="1"/>
  <text x="502" y="31" class="mono lbl">PRIMARY INTERESTS</text>
  <text x="502" y="51" class="mono val">AI/ML · Backend · System Design</text>

  <line x1="840" y1="18" x2="840" y2="58" stroke="{p['border']}" stroke-width="1"/>
  <text x="862" y="31" class="mono lbl">GITHUB SNAPSHOT ({updated})</text>
  <text x="862" y="51" class="mono accent">{repos} Repos  |  {stars} Stars</text>
</svg>
"""


def main() -> int:
    data = {}
    if config.STATS_FILE.exists():
        data = json.loads(config.STATS_FILE.read_text(encoding="utf-8"))

    config.ABOUT_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (config.ABOUT_ASSETS_DIR / "terminal.svg").write_text(build_terminal_svg(), encoding="utf-8")
    (config.ABOUT_ASSETS_DIR / "profile_cards.svg").write_text(build_profile_cards_svg(), encoding="utf-8")
    (config.ABOUT_ASSETS_DIR / "developer_status.svg").write_text(build_status_svg(data), encoding="utf-8")
    print(f"Generated About Me SVGs in {config.ABOUT_ASSETS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
