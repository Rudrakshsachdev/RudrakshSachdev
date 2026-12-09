"""Generate custom SVG statistics dashboard from cached GitHub data."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config


def fmt(val: int | None, suffix: str = "") -> str:
    if val is None:
        return "—"
    return f"{val:,}{suffix}"


def build_stats_svg(data: dict) -> str:
    p = config.PALETTE
    profile = data.get("profile", {})
    contrib = data.get("contributions", {})
    generated_at = (data.get("generated_at") or "")[:10]

    cards = [
        ("PUBLIC REPOS", fmt(profile.get("public_repos")), p["primary"]),
        ("TOTAL STARS", fmt(profile.get("total_stars")), p["secondary_accent"]),
        ("TOTAL COMMITS", fmt(contrib.get("total_commits")), p["primary"]),
        ("PULL REQUESTS", fmt(contrib.get("total_prs")), p["secondary_accent"]),
        ("ISSUES OPENED", fmt(contrib.get("total_issues")), p["primary"]),
        ("CURRENT STREAK", fmt(contrib.get("current_streak"), "d"), p["secondary_accent"]),
        ("LONGEST STREAK", fmt(contrib.get("longest_streak"), "d"), p["primary"]),
        ("FOLLOWERS", fmt(profile.get("followers")), p["secondary_accent"]),
    ]

    card_svgs = []
    cols = 4
    card_w, card_h = 266, 86
    gap_x, gap_y = 18, 16
    start_x, start_y = 32, 68

    for idx, (label, value, accent) in enumerate(cards):
        row = idx // cols
        col = idx % cols
        x = start_x + col * (card_w + gap_x)
        y = start_y + row * (card_h + gap_y)
        card_svgs.append(
            f"""  <g transform="translate({x}, {y})">
    <rect width="{card_w}" height="{card_h}" rx="10" fill="{p['secondary']}" stroke="{p['border']}" stroke-width="1"/>
    <rect x="0" y="14" width="3" height="58" rx="1.5" fill="{accent}"/>
    <text x="18" y="34" class="mono label">{label}</text>
    <text x="18" y="66" class="sans val" fill="{p['text']}">{value}</text>
  </g>"""
        )

    cards_block = "\n".join(card_svgs)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 280" width="100%" height="280" role="img" aria-label="GitHub Statistics Dashboard">
  <defs>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
      .title {{ font-size: 16px; font-weight: 700; fill: {p['text']}; letter-spacing: 1px; }}
      .meta {{ font-size: 12px; fill: {p['muted']}; }}
      .label {{ font-size: 11px; font-weight: 600; fill: {p['muted']}; letter-spacing: 1.2px; }}
      .val {{ font-size: 26px; font-weight: 800; }}
    </style>
  </defs>

  <rect width="1180" height="280" rx="14" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.5"/>
  <text x="32" y="40" class="mono title">GITHUB ANALYTICS // OVERVIEW</text>
  <text x="1148" y="40" text-anchor="end" class="mono meta">Updated: {generated_at}</text>
  <line x1="32" y1="52" x2="1148" y2="52" stroke="{p['border']}" stroke-width="1"/>

{cards_block}
</svg>
"""


def main() -> int:
    if not config.STATS_FILE.exists():
        print(f"Missing {config.STATS_FILE}. Run fetch_github_data.py first.", file=sys.stderr)
        return 1
    data = json.loads(config.STATS_FILE.read_text(encoding="utf-8"))
    config.ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out = config.ASSETS_DIR / "stats.svg"
    out.write_text(build_stats_svg(data), encoding="utf-8")
    print(f"Generated {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
