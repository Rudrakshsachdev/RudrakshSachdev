"""Generate the premium Profile Footer SVG."""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config


def build_footer_svg(last_updated: str = "") -> str:
    p = config.PALETTE
    name = html.escape(config.DEVELOPER["name"].upper())
    meta_parts = [
        "ENGINEERED WITH PYTHON",
        "AUTOMATED WITH GITHUB ACTIONS",
    ]
    if last_updated:
        meta_parts.append(f"LAST UPDATED: {html.escape(last_updated)}")
    meta_line = "   |   ".join(meta_parts)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1180 260" width="100%" height="260" role="img" aria-label="Profile Footer">
  <defs>
    <linearGradient id="foot-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['primary']}"/>
      <stop offset="100%" stop-color="{p['secondary_accent']}"/>
    </linearGradient>
    <style>
      .mono {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
      .closing {{ font-size: 15px; font-weight: 600; fill: {p['text']}; letter-spacing: 0.4px; }}
      .sig-name {{ font-size: 20px; font-weight: 800; fill: {p['text']}; letter-spacing: 3px; }}
      .sig-sub {{ font-size: 11.5px; font-weight: 600; fill: url(#foot-grad); letter-spacing: 2px; }}
      .term-cmd {{ font-size: 12px; fill: {p['primary']}; }}
      .term-out {{ font-size: 11.5px; fill: {p['muted']}; }}
      .term-done {{ font-size: 11.5px; font-weight: 700; fill: {p['secondary_accent']}; }}
      .meta {{ font-size: 10.5px; fill: {p['muted']}; letter-spacing: 1px; }}
    </style>
  </defs>

  <rect width="1180" height="260" rx="14" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.5"/>
  <rect x="0" y="0" width="1180" height="2" rx="1" fill="url(#foot-grad)" opacity="0.7"/>

  <!-- Layer A: Closing Statement -->
  <text x="590" y="42" text-anchor="middle" class="sans closing">Building systems. Exploring intelligence. Engineering what's next.</text>

  <!-- Layer B: Developer Signature -->
  <text x="590" y="84" text-anchor="middle" class="sans sig-name">{name}</text>
  <rect x="440" y="94" width="300" height="2" rx="1" fill="url(#foot-grad)">
    <animate attributeName="opacity" values="0.45;1;0.45" dur="4s" repeatCount="indefinite"/>
  </rect>
  <text x="590" y="116" text-anchor="middle" class="mono sig-sub">FULL-STACK ENGINEERING | AI/ML | SYSTEM DESIGN</text>

  <!-- Terminal Closing Sequence -->
  <rect x="240" y="136" width="700" height="70" rx="8" fill="{p['secondary']}" stroke="{p['border']}" stroke-width="1"/>
  <text x="260" y="158" class="mono term-cmd">$ echo &quot;Thanks for exploring my work.&quot;</text>
  <text x="260" y="178" class="mono term-out">&gt; Keep building.   &gt; Keep experimenting.   &gt; Keep engineering.</text>
  <text x="260" y="196" class="mono term-done">[PROCESS COMPLETED]</text>

  <!-- Layer C: Technical Footer Metadata -->
  <line x1="40" y1="224" x2="1140" y2="224" stroke="{p['border']}" stroke-width="1"/>
  <text x="590" y="244" text-anchor="middle" class="mono meta">{meta_line}</text>
</svg>
"""


def main() -> int:
    last_updated = ""
    if config.STATS_FILE.exists():
        data = json.loads(config.STATS_FILE.read_text(encoding="utf-8"))
        last_updated = (data.get("generated_at") or "")[:10]

    config.FOOTER_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out = config.FOOTER_ASSETS_DIR / "profile-footer.svg"
    out.write_text(build_footer_svg(last_updated=last_updated), encoding="utf-8")
    print(f"Generated {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
