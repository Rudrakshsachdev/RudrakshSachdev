"""Generate the interactive Developer Terminal SVG."""

from __future__ import annotations

import html
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config


def build_developer_terminal_svg() -> str:
    p = config.PALETTE
    dev = config.DEVELOPER
    name = html.escape(dev["name"])
    degree = html.escape(dev["degree"])
    spec = html.escape(dev["specialization"])
    uni = html.escape(dev["university"])
    handle = html.escape(dev["handle"])
    surface = "#111820"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 390" width="100%" height="390" role="img" aria-label="Developer Terminal">
  <defs>
    <linearGradient id="term-accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['primary']}"/>
      <stop offset="100%" stop-color="{p['secondary_accent']}"/>
    </linearGradient>
    <pattern id="term-bg-grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{p['border']}" stroke-width="0.45" stroke-opacity="0.3"/>
    </pattern>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .bar-txt {{ font-size: 12px; fill: {p['muted']}; }}
      .prompt {{ font-size: 13px; font-weight: 700; fill: {p['secondary_accent']}; }}
      .cmd {{ font-size: 13px; font-weight: 700; fill: {p['primary']}; }}
      .out {{ font-size: 12.5px; fill: {p['text']}; }}
      .muted {{ font-size: 12.5px; fill: {p['muted']}; }}
      .link {{ font-size: 12.5px; fill: {p['primary']}; font-weight: 600; }}
      .cursor {{ fill: {p['primary']}; animation: blink 1s step-end infinite; }}
      .s1 {{ opacity: 0; animation: show 0.45s ease forwards 0.2s; }}
      .s2 {{ opacity: 0; animation: show 0.45s ease forwards 0.8s; }}
      .s3 {{ opacity: 0; animation: show 0.45s ease forwards 1.4s; }}
      .s4 {{ opacity: 0; animation: show 0.45s ease forwards 2.0s; }}
      .s5 {{ opacity: 0; animation: show 0.45s ease forwards 2.6s; }}
      .s6 {{ opacity: 0; animation: show 0.45s ease forwards 3.1s; }}
      .s7 {{ opacity: 0; animation: show 0.4s ease forwards 3.6s; }}
      @keyframes show {{ to {{ opacity: 1; }} }}
      @keyframes blink {{ 0%, 50% {{ opacity: 1; }} 51%, 100% {{ opacity: 0; }} }}
    </style>
  </defs>

  <rect width="1180" height="390" rx="12" fill="{surface}" stroke="{p['border']}" stroke-width="1.5"/>
  <rect width="1180" height="390" rx="12" fill="url(#term-bg-grid)"/>
  <rect x="1" y="1" width="1178" height="2.5" rx="1.25" fill="url(#term-accent)" opacity="0.75"/>

  <!-- macOS Title Bar -->
  <rect x="1" y="2" width="1178" height="36" rx="11" fill="{p['bg']}"/>
  <line x1="1" y1="38" x2="1179" y2="38" stroke="{p['border']}" stroke-width="1"/>
  <circle cx="24" cy="20" r="5.5" fill="#EF4444"/>
  <circle cx="44" cy="20" r="5.5" fill="#F59E0B"/>
  <circle cx="64" cy="20" r="5.5" fill="#10B981"/>
  <text x="590" y="24" text-anchor="middle" class="mono bar-txt">rudraksh@workstation: ~/profile — zsh</text>

  <!-- Left Column -->
  <g class="s1" transform="translate(28, 66)">
    <text x="0" y="0" class="mono prompt">$</text>
    <text x="16" y="0" class="mono cmd">whoami</text>
    <text x="0" y="22" class="mono out" font-weight="700">{name}</text>
    <text x="0" y="40" class="mono muted">Full-Stack &amp; AI/ML Engineer</text>
  </g>

  <g class="s2" transform="translate(28, 144)">
    <text x="0" y="0" class="mono prompt">$</text>
    <text x="16" y="0" class="mono cmd">education --current</text>
    <text x="0" y="22" class="mono out">{degree}</text>
    <text x="0" y="40" class="mono muted">Specialization: {spec}</text>
    <text x="0" y="58" class="mono muted">{uni}</text>
  </g>

  <g class="s3" transform="translate(28, 240)">
    <text x="0" y="0" class="mono prompt">$</text>
    <text x="16" y="0" class="mono cmd">experience --current</text>
    <text x="0" y="22" class="mono out" font-weight="700">Full-Stack &amp; Service Engineer Intern</text>
    <text x="0" y="40" class="mono muted">Hanku.ai</text>
  </g>

  <!-- Vertical Divider -->
  <line x1="585" y1="54" x2="585" y2="335" stroke="{p['border']}" stroke-width="1" stroke-dasharray="4 4"/>

  <!-- Right Column -->
  <g class="s4" transform="translate(615, 66)">
    <text x="0" y="0" class="mono prompt">$</text>
    <text x="16" y="0" class="mono cmd">interests --list</text>
    <text x="0" y="22" class="mono out">&#9656; Artificial Intelligence</text>
    <text x="0" y="40" class="mono out">&#9656; Backend Engineering</text>
    <text x="0" y="58" class="mono out">&#9656; Full-Stack Development</text>
    <text x="0" y="76" class="mono out">&#9656; System Design</text>
    <text x="0" y="94" class="mono out">&#9656; Research &amp; Automation</text>
  </g>

  <g class="s5" transform="translate(615, 198)">
    <text x="0" y="0" class="mono prompt">$</text>
    <text x="16" y="0" class="mono cmd">github --profile</text>
    <text x="0" y="22" class="mono link">github.com/{handle}</text>
  </g>

  <g class="s6" transform="translate(615, 256)">
    <text x="0" y="0" class="mono prompt">$</text>
    <text x="16" y="0" class="mono cmd">portfolio --open</text>
    <text x="0" y="22" class="mono link">rudrakshsachdeva.vercel.app</text>
  </g>

  <!-- Bottom Active Prompt -->
  <g class="s7" transform="translate(28, 360)">
    <text x="0" y="0" class="mono prompt">$</text>
    <text x="16" y="0" class="mono muted">session_active</text>
    <rect x="136" y="-11" width="8" height="15" rx="1" class="cursor"/>
  </g>
</svg>
"""


def main() -> int:
    config.TERMINAL_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out = config.TERMINAL_ASSETS_DIR / "developer-terminal.svg"
    out.write_text(build_developer_terminal_svg(), encoding="utf-8")
    print(f"Generated {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
