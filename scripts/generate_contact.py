"""Generate clickable contact cards for the Connect With Me section."""

from __future__ import annotations

import html
import sys
import textwrap
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config
from scripts.icon_manager import extract_inner_svg

LINKEDIN_ICON = '<path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>'
PORTFOLIO_ICON = '<circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="1.8"/><line x1="2" y1="12" x2="22" y2="12" stroke="currentColor" stroke-width="1.6"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z" fill="none" stroke="currentColor" stroke-width="1.6"/>'


def _github_icon() -> tuple[str, str]:
    gh_path = config.TECH_ASSETS_DIR / "tools" / "github.svg"
    if gh_path.exists():
        return extract_inner_svg(gh_path.read_text(encoding="utf-8"))
    return "0 0 24 24", '<circle cx="12" cy="12" r="10"/>'


def build_contact_card_svg(
    title: str,
    subtitle: str,
    description: str,
    accent: str,
    viewbox: str,
    inner_icon: str,
    icon_color: str,
) -> str:
    p = config.PALETTE
    lines = textwrap.wrap(description, width=42)[:2]
    l1 = html.escape(lines[0]) if len(lines) > 0 else ""
    l2 = html.escape(lines[1]) if len(lines) > 1 else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 376 142" width="100%" height="142" role="img" aria-label="{html.escape(title)}">
  <defs>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
      .title {{ font-size: 16px; font-weight: 700; fill: {p['text']}; }}
      .sub {{ font-size: 11.5px; fill: {accent}; font-weight: 600; }}
      .desc {{ font-size: 12.5px; fill: {p['muted']}; }}
      .cta {{ font-size: 11px; fill: {accent}; font-weight: 700; }}
    </style>
  </defs>
  <rect width="376" height="142" rx="12" fill="{p['secondary']}" stroke="{p['border']}" stroke-width="1.2"/>
  <rect x="0" y="0" width="376" height="2.5" rx="1.25" fill="{accent}"/>

  <rect x="20" y="20" width="36" height="36" rx="8" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1"/>
  <svg x="27" y="27" width="22" height="22" viewBox="{viewbox}" fill="{icon_color}" color="{icon_color}">
    {inner_icon}
  </svg>

  <text x="68" y="36" class="sans title">{html.escape(title)}</text>
  <text x="68" y="53" class="mono sub">{html.escape(subtitle)}</text>

  <text x="20" y="84" class="sans desc">{l1}</text>
  <text x="20" y="102" class="sans desc">{l2}</text>

  <text x="356" y="126" text-anchor="end" class="mono cta">CONNECT &#8594;</text>
</svg>
"""


def main() -> int:
    p = config.PALETTE
    dev = config.DEVELOPER
    config.CONTACT_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    gh_vb, gh_inner = _github_icon()
    cards = {
        "github.svg": build_contact_card_svg(
            title="GitHub",
            subtitle=f"@{dev['handle']}",
            description="Explore my repositories, engineering experiments, and open-source work.",
            accent=p["primary"],
            viewbox=gh_vb,
            inner_icon=gh_inner,
            icon_color=p["text"],
        ),
        "linkedin.svg": build_contact_card_svg(
            title="LinkedIn",
            subtitle="Rudraksh Sachdeva",
            description="Connect professionally and follow my engineering journey.",
            accent=p["secondary_accent"],
            viewbox="0 0 24 24",
            inner_icon=LINKEDIN_ICON,
            icon_color="#0A66C2",
        ),
        "portfolio.svg": build_contact_card_svg(
            title="Portfolio",
            subtitle="rudrakshsachdeva.vercel.app",
            description="Explore my work, projects, and developer profile.",
            accent=p["primary"],
            viewbox="0 0 24 24",
            inner_icon=PORTFOLIO_ICON,
            icon_color=p["secondary_accent"],
        ),
    }

    for fname, svg in cards.items():
        (config.CONTACT_ASSETS_DIR / fname).write_text(svg, encoding="utf-8")

    print(f"Generated contact cards in {config.CONTACT_ASSETS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
