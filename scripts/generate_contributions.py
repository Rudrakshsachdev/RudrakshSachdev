"""Generate custom SVG contribution heatmap and monthly activity chart."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config


def level_color(count: int) -> str:
    if count <= 0:
        return "#161B22"
    if count <= 2:
        return "#0E4429"
    if count <= 5:
        return "#006D32"
    if count <= 9:
        return "#2DD4BF"
    return "#38BDF8"


def build_heatmap_svg(data: dict) -> str:
    p = config.PALETTE
    contrib = data.get("contributions", {})
    weeks = contrib.get("weeks") or []
    total = contrib.get("total_contributions")
    total_str = f"{total:,} contributions in the last year" if total is not None else "Requires GITHUB_TOKEN for GraphQL calendar"

    cells = []
    if weeks:
        start_x, start_y = 32, 68
        cell, gap = 17, 4
        for w_idx, week in enumerate(weeks[-52:]):
            days = week.get("contributionDays") or []
            for d_idx, day in enumerate(days[:7]):
                x = start_x + w_idx * (cell + gap)
                y = start_y + d_idx * (cell + gap)
                color = level_color(int(day.get("contributionCount", 0)))
                cells.append(
                    f'  <rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{color}" stroke="{p["border"]}" stroke-width="0.5"/>'
                )
    else:
        cells.append(
            f'  <text x="590" y="145" text-anchor="middle" class="mono meta">Contribution heatmap populates automatically when run with GITHUB_TOKEN in GitHub Actions.</text>'
        )

    cells_block = "\n".join(cells)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 245" width="100%" height="245" role="img" aria-label="GitHub Contribution Heatmap">
  <defs>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .title {{ font-size: 16px; font-weight: 700; fill: {p['text']}; letter-spacing: 1px; }}
      .meta {{ font-size: 12px; fill: {p['muted']}; }}
    </style>
  </defs>
  <rect width="1180" height="245" rx="14" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.5"/>
  <text x="32" y="38" class="mono title">CONTRIBUTION HEATMAP // 52 WEEKS</text>
  <text x="1148" y="38" text-anchor="end" class="mono meta">{total_str}</text>
  <line x1="32" y1="50" x2="1148" y2="50" stroke="{p['border']}" stroke-width="1"/>
{cells_block}
</svg>
"""


def build_activity_svg(data: dict) -> str:
    p = config.PALETTE
    monthly = (data.get("contributions") or {}).get("monthly_contributions") or {}
    items = sorted(monthly.items())[-12:]

    bars = []
    if items:
        max_val = max(v for _, v in items) or 1
        chart_x, chart_y = 54, 70
        chart_w, chart_h = 1090, 145
        slot_w = chart_w / len(items)
        bar_w = min(44, slot_w * 0.55)

        for idx, (month, count) in enumerate(items):
            h = max(4, (count / max_val) * chart_h)
            x = chart_x + idx * slot_w + (slot_w - bar_w) / 2
            y = chart_y + chart_h - h
            label = month[2:]  # YY-MM
            bars.append(
                f'  <rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h:.1f}" rx="4" fill="url(#bar-grad)"/>'
            )
            bars.append(
                f'  <text x="{x + bar_w / 2:.1f}" y="{y - 6:.1f}" text-anchor="middle" class="mono val">{count}</text>'
            )
            bars.append(
                f'  <text x="{x + bar_w / 2:.1f}" y="{chart_y + chart_h + 20}" text-anchor="middle" class="mono meta">{label}</text>'
            )
    else:
        bars.append(
            f'  <text x="590" y="145" text-anchor="middle" class="mono meta">Monthly activity trend populates automatically when run with GITHUB_TOKEN in GitHub Actions.</text>'
        )

    bars_block = "\n".join(bars)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 260" width="100%" height="260" role="img" aria-label="Monthly Contribution Activity">
  <defs>
    <linearGradient id="bar-grad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{p['primary']}"/>
      <stop offset="100%" stop-color="{p['secondary_accent']}"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .title {{ font-size: 16px; font-weight: 700; fill: {p['text']}; letter-spacing: 1px; }}
      .meta {{ font-size: 11px; fill: {p['muted']}; }}
      .val {{ font-size: 11px; font-weight: 700; fill: {p['text']}; }}
    </style>
  </defs>
  <rect width="1180" height="260" rx="14" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.5"/>
  <text x="32" y="38" class="mono title">MONTHLY CONTRIBUTION ACTIVITY</text>
  <text x="1148" y="38" text-anchor="end" class="mono meta">Last 12 Months</text>
  <line x1="32" y1="50" x2="1148" y2="50" stroke="{p['border']}" stroke-width="1"/>
{bars_block}
</svg>
"""


def main() -> int:
    if not config.STATS_FILE.exists():
        print(f"Missing {config.STATS_FILE}. Run fetch_github_data.py first.", file=sys.stderr)
        return 1
    data = json.loads(config.STATS_FILE.read_text(encoding="utf-8"))
    config.ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    heatmap_out = config.ASSETS_DIR / "contributions.svg"
    activity_out = config.ASSETS_DIR / "activity.svg"
    heatmap_out.write_text(build_heatmap_svg(data), encoding="utf-8")
    activity_out.write_text(build_activity_svg(data), encoding="utf-8")
    print(f"Generated {heatmap_out} and {activity_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
