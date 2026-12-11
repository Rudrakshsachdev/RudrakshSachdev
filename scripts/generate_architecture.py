"""Generate compact project-specific architecture pipeline SVGs."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config


def generate_architecture_svg(project: dict) -> str:
    p = config.PALETTE
    steps: list[str] = project.get("architecture") or []
    name = html.escape(project["name"])
    count = max(len(steps), 1)

    width = 1120
    height = 116
    node_w = 176
    node_h = 52
    gap = (width - 60 - count * node_w) / max(count - 1, 1)

    nodes = []
    for idx, step in enumerate(steps):
        x = 30 + idx * (node_w + gap)
        y = 42
        accent = p["primary"] if idx % 2 == 0 else p["secondary_accent"]
        safe_step = html.escape(step)
        nodes.append(
            f"""  <g transform="translate({x:.1f}, {y})">
    <rect width="{node_w}" height="{node_h}" rx="8" fill="{p['secondary']}" stroke="{p['border']}" stroke-width="1.2"/>
    <rect x="0" y="0" width="{node_w}" height="2.5" rx="1.25" fill="{accent}"/>
    <text x="{node_w / 2}" y="31" text-anchor="middle" class="mono step">{safe_step}</text>
  </g>"""
        )
        if idx < count - 1:
            ax1 = x + node_w + 4
            ax2 = x + node_w + gap - 6
            ay = y + node_h / 2
            nodes.append(
                f'  <line x1="{ax1:.1f}" y1="{ay}" x2="{ax2:.1f}" y2="{ay}" stroke="{p["primary"]}" stroke-width="1.6" stroke-dasharray="4 3"/>'
                f'<polygon points="{ax2:.1f},{ay - 4} {ax2 + 6:.1f},{ay} {ax2:.1f},{ay + 4}" fill="{p["secondary_accent"]}"/>'
            )

    body = "\n".join(nodes)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="{height}" role="img" aria-label="{name} Architecture">
  <defs>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .lbl {{ font-size: 11px; font-weight: 700; fill: {p['muted']}; letter-spacing: 1.1px; }}
      .step {{ font-size: 12px; font-weight: 600; fill: {p['text']}; }}
    </style>
  </defs>
  <rect width="{width}" height="{height}" rx="12" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.2"/>
  <text x="30" y="26" class="mono lbl">ARCHITECTURE // {name.upper()}</text>
{body}
</svg>
"""


def main() -> int:
    if not config.FEATURED_PROJECTS_FILE.exists():
        print(f"Missing {config.FEATURED_PROJECTS_FILE}. Run fetch_projects.py first.", file=sys.stderr)
        return 1
    data = json.loads(config.FEATURED_PROJECTS_FILE.read_text(encoding="utf-8"))
    config.ARCH_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for proj in data.get("projects", []):
        out = config.ARCH_ASSETS_DIR / f"{proj['slug']}-architecture.svg"
        out.write_text(generate_architecture_svg(proj), encoding="utf-8")
    print(f"Generated architecture SVGs in {config.ARCH_ASSETS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
