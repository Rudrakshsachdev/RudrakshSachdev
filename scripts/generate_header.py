"""Generate the custom animated SVG hero header for the GitHub profile README."""

from __future__ import annotations

import html
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config


def build_header_svg() -> str:
    p = config.PALETTE
    name = html.escape(config.DEVELOPER["name"].upper())
    title = html.escape(config.DEVELOPER["title"])
    lines = [html.escape(line) for line in config.DEVELOPER["typing_lines"]]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 320" width="100%" height="320" role="img" aria-label="{name} - {title}">
  <defs>
    <linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{p['bg']}"/>
      <stop offset="55%" stop-color="#0F172A"/>
      <stop offset="100%" stop-color="{p['secondary']}"/>
    </linearGradient>

    <linearGradient id="accent-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['primary']}"/>
      <stop offset="100%" stop-color="{p['secondary_accent']}"/>
    </linearGradient>

    <radialGradient id="glow-orb-1" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{p['primary']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{p['primary']}" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="glow-orb-2" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{p['secondary_accent']}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{p['secondary_accent']}" stop-opacity="0"/>
    </radialGradient>

    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="{p['border']}" stroke-width="0.6" stroke-opacity="0.45"/>
    </pattern>

    <filter id="soft-glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="3" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>

    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }}
      .name {{ font-size: 46px; font-weight: 800; letter-spacing: 3px; fill: {p['text']}; }}
      .subtitle {{ font-size: 16px; font-weight: 600; letter-spacing: 2.5px; fill: url(#accent-grad); }}
      .term-text {{ font-size: 14px; fill: {p['muted']}; }}
      .prompt {{ font-size: 18px; font-weight: 600; fill: {p['secondary_accent']}; }}
      .type-line {{ font-size: 18px; fill: {p['text']}; opacity: 0; }}
      .line-1 {{ animation: cycle1 12s infinite; }}
      .line-2 {{ animation: cycle2 12s infinite; }}
      .line-3 {{ animation: cycle3 12s infinite; }}
      .cursor {{ fill: {p['primary']}; animation: blink 1s step-end infinite; }}
      .float-1 {{ animation: floatY 6s ease-in-out infinite; }}
      .float-2 {{ animation: floatY 8s ease-in-out infinite reverse; }}
      @keyframes cycle1 {{
        0%, 28% {{ opacity: 1; }}
        33%, 100% {{ opacity: 0; }}
      }}
      @keyframes cycle2 {{
        0%, 33% {{ opacity: 0; }}
        36%, 61% {{ opacity: 1; }}
        66%, 100% {{ opacity: 0; }}
      }}
      @keyframes cycle3 {{
        0%, 66% {{ opacity: 0; }}
        69%, 95% {{ opacity: 1; }}
        100% {{ opacity: 0; }}
      }}
      @keyframes blink {{
        0%, 50% {{ opacity: 1; }}
        51%, 100% {{ opacity: 0; }}
      }}
      @keyframes floatY {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-8px); }}
      }}
    </style>
  </defs>

  <!-- Base & Grid -->
  <rect width="1200" height="320" rx="14" fill="url(#bg-grad)" stroke="{p['border']}" stroke-width="1.5"/>
  <rect width="1200" height="320" rx="14" fill="url(#grid)"/>

  <!-- Ambient Glow Orbs -->
  <circle cx="220" cy="90" r="190" fill="url(#glow-orb-1)" class="float-1"/>
  <circle cx="980" cy="240" r="210" fill="url(#glow-orb-2)" class="float-2"/>

  <!-- Subtle Floating Particles -->
  <g fill="{p['primary']}" opacity="0.45">
    <circle cx="140" cy="240" r="2.2">
      <animate attributeName="opacity" values="0.2;0.8;0.2" dur="4s" repeatCount="indefinite"/>
    </circle>
    <circle cx="1060" cy="95" r="2.5">
      <animate attributeName="opacity" values="0.2;0.9;0.2" dur="5.5s" repeatCount="indefinite"/>
    </circle>
    <circle cx="880" cy="70" r="1.8" fill="{p['secondary_accent']}">
      <animate attributeName="opacity" values="0.3;0.85;0.3" dur="3.8s" repeatCount="indefinite"/>
    </circle>
    <circle cx="310" cy="270" r="2" fill="{p['secondary_accent']}">
      <animate attributeName="opacity" values="0.2;0.75;0.2" dur="4.6s" repeatCount="indefinite"/>
    </circle>
  </g>

  <!-- Terminal Header Bar -->
  <rect x="24" y="20" width="1152" height="34" rx="8" fill="{p['secondary']}" fill-opacity="0.85" stroke="{p['border']}" stroke-width="1"/>
  <circle cx="46" cy="37" r="5.5" fill="#EF4444"/>
  <circle cx="66" cy="37" r="5.5" fill="#F59E0B"/>
  <circle cx="86" cy="37" r="5.5" fill="#10B981"/>
  <text x="110" y="42" class="mono term-text">rudraksh@github: ~/profile</text>
  <text x="1154" y="42" text-anchor="end" class="mono term-text">status: online</text>

  <!-- Main Identity -->
  <text x="600" y="132" text-anchor="middle" class="sans name" filter="url(#soft-glow)">{name}</text>
  <text x="600" y="168" text-anchor="middle" class="mono subtitle">{title}</text>

  <!-- Glowing Divider -->
  <rect x="420" y="188" width="360" height="2" rx="1" fill="url(#accent-grad)" opacity="0.85"/>

  <!-- Terminal Typing Area -->
  <rect x="280" y="214" width="640" height="54" rx="8" fill="{p['secondary']}" fill-opacity="0.9" stroke="{p['border']}" stroke-width="1"/>
  <text x="304" y="247" class="mono prompt">&gt;_</text>

  <text x="342" y="247" class="mono type-line line-1">{lines[0]}</text>
  <text x="342" y="247" class="mono type-line line-2">{lines[1]}</text>
  <text x="342" y="247" class="mono type-line line-3">{lines[2]}</text>
  <rect x="892" y="231" width="9" height="20" rx="1" class="cursor"/>

  <!-- Corner Tech Accents -->
  <path d="M 12 36 L 12 12 L 36 12" fill="none" stroke="{p['primary']}" stroke-width="2" stroke-opacity="0.6"/>
  <path d="M 1164 12 L 1188 12 L 1188 36" fill="none" stroke="{p['secondary_accent']}" stroke-width="2" stroke-opacity="0.6"/>
  <path d="M 12 284 L 12 308 L 36 308" fill="none" stroke="{p['secondary_accent']}" stroke-width="2" stroke-opacity="0.6"/>
  <path d="M 1164 308 L 1188 308 L 1188 284" fill="none" stroke="{p['primary']}" stroke-width="2" stroke-opacity="0.6"/>
</svg>
"""


def main() -> int:
    config.ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    output_path = config.ASSETS_DIR / "header.svg"
    output_path.write_text(build_header_svg(), encoding="utf-8")
    print(f"Generated {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
