"""Generate Spotlight and compact Featured Project SVG cards."""

from __future__ import annotations

import html
import json
import sys
import textwrap
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config
from scripts.icon_manager import extract_inner_svg

TECH_LOOKUP: dict[str, tuple[str, str]] = {}
for cat, group in config.TECH_STACK.items():
    for item in group["items"]:
        TECH_LOOKUP[item["slug"]] = (cat, item["color"])


def _embed_tech_icons(slugs: list[str], start_x: int, y: int) -> str:
    p = config.PALETTE
    parts = []
    x = start_x
    for slug in slugs[:5]:
        cat, color = TECH_LOOKUP.get(slug, ("tools", p["primary"]))
        icon_path = config.TECH_ASSETS_DIR / cat / f"{slug}.svg"
        if icon_path.exists():
            vb, inner = extract_inner_svg(icon_path.read_text(encoding="utf-8"))
        else:
            vb, inner = "0 0 24 24", '<circle cx="12" cy="12" r="8"/>'
        parts.append(
            f'<rect x="{x}" y="{y}" width="28" height="28" rx="6" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1"/>'
            f'<svg x="{x + 5}" y="{y + 5}" width="18" height="18" viewBox="{vb}" fill="{color}">{inner}</svg>'
        )
        x += 34
    return "\n  ".join(parts)


def generate_spotlight_card(proj: dict) -> str:
    p = config.PALETTE
    act = proj.get("activity", {})
    name = html.escape(proj["name"])
    cat = html.escape(proj["category"].upper())
    tagline = html.escape(proj["tagline"])
    prob = html.escape(proj["problem"])
    sol = html.escape(proj["solution"])
    icons = _embed_tech_icons(proj.get("tech_stack", []), 28, 178)

    stats = f"★ {act.get('stars', 0)}   ⑂ {act.get('forks', 0)}   ! {act.get('open_issues', 0)}   {act.get('primary_language', 'Multi')}   Updated {act.get('pushed_at', '')}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 232" width="100%" height="232" role="img" aria-label="{name} Spotlight">
  <defs>
    <linearGradient id="spot-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['primary']}"/>
      <stop offset="100%" stop-color="{p['secondary_accent']}"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
      .badge {{ font-size: 10.5px; font-weight: 700; fill: {p['bg']}; letter-spacing: 1px; }}
      .title {{ font-size: 22px; font-weight: 800; fill: {p['text']}; }}
      .tag {{ font-size: 13.5px; font-weight: 600; fill: {p['primary']}; }}
      .lbl {{ font-size: 11px; font-weight: 700; fill: {p['secondary_accent']}; letter-spacing: 1px; }}
      .body {{ font-size: 13px; fill: {p['muted']}; }}
      .stats {{ font-size: 12px; fill: {p['muted']}; }}
    </style>
  </defs>
  <rect width="1180" height="232" rx="14" fill="{p['secondary']}" stroke="{p['border']}" stroke-width="1.5"/>
  <rect x="0" y="0" width="1180" height="3" rx="1.5" fill="url(#spot-grad)"/>

  <rect x="28" y="22" width="142" height="22" rx="5" fill="url(#spot-grad)"/>
  <text x="99" y="37" text-anchor="middle" class="mono badge">SPOTLIGHT // {cat}</text>

  <text x="28" y="76" class="sans title">{name}</text>
  <text x="28" y="98" class="sans tag">{tagline}</text>

  <text x="28" y="128" class="mono lbl">PROBLEM:</text>
  <text x="104" y="128" class="sans body">{prob}</text>

  <text x="28" y="152" class="mono lbl">SOLUTION:</text>
  <text x="112" y="152" class="sans body">{sol}</text>

  {icons}
  <text x="1152" y="197" text-anchor="end" class="mono stats">{html.escape(stats)}</text>
</svg>
"""


def generate_project_card(proj: dict) -> str:
    p = config.PALETTE
    act = proj.get("activity", {})
    name = html.escape(proj["name"])
    cat = html.escape(proj["category"].upper())
    tagline = html.escape(proj["tagline"])
    lines = textwrap.wrap(proj["solution"], width=64)[:2]
    l1 = html.escape(lines[0]) if len(lines) > 0 else ""
    l2 = html.escape(lines[1]) if len(lines) > 1 else ""
    icons = _embed_tech_icons(proj.get("tech_stack", []), 22, 162)
    stats = f"★ {act.get('stars', 0)}  ⑂ {act.get('forks', 0)}  {act.get('primary_language', '')}  {act.get('pushed_at', '')}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 576 208" width="100%" height="208" role="img" aria-label="{name}">
  <defs>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
      .cat {{ font-size: 10.5px; font-weight: 700; fill: {p['secondary_accent']}; letter-spacing: 1px; }}
      .title {{ font-size: 18px; font-weight: 800; fill: {p['text']}; }}
      .tag {{ font-size: 12.5px; font-weight: 600; fill: {p['primary']}; }}
      .body {{ font-size: 12.5px; fill: {p['muted']}; }}
      .stats {{ font-size: 11.5px; fill: {p['muted']}; }}
    </style>
  </defs>
  <rect width="576" height="208" rx="12" fill="{p['secondary']}" stroke="{p['border']}" stroke-width="1.2"/>
  <rect x="0" y="16" width="3" height="176" rx="1.5" fill="{p['primary']}"/>

  <text x="22" y="32" class="mono cat">{cat}</text>
  <text x="22" y="58" class="sans title">{name}</text>
  <text x="22" y="80" class="sans tag">{tagline}</text>
  <text x="22" y="108" class="sans body">{l1}</text>
  <text x="22" y="126" class="sans body">{l2}</text>

  {icons}
  <text x="554" y="181" text-anchor="end" class="mono stats">{html.escape(stats)}</text>
</svg>
"""


def main() -> int:
    if not config.FEATURED_PROJECTS_FILE.exists():
        print(f"Missing {config.FEATURED_PROJECTS_FILE}. Run fetch_projects.py first.", file=sys.stderr)
        return 1
    data = json.loads(config.FEATURED_PROJECTS_FILE.read_text(encoding="utf-8"))
    config.PROJECTS_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for proj in data.get("projects", []):
        out = config.PROJECTS_ASSETS_DIR / f"{proj['slug']}.svg"
        svg = generate_spotlight_card(proj) if proj.get("spotlight") else generate_project_card(proj)
        out.write_text(svg, encoding="utf-8")
    print(f"Generated project cards in {config.PROJECTS_ASSETS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
