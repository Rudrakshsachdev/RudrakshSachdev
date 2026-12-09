"""Download, cache, and validate authentic brand SVG icons from Simple Icons."""

from __future__ import annotations

import logging
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config

logger = logging.getLogger(__name__)
SIMPLE_ICONS_CDN = "https://cdn.simpleicons.org"


def fetch_icon_svg(category: str, slug: str, timeout: int = 12) -> str | None:
    """Return cached SVG content or download from Simple Icons CDN and validate XML."""
    target_dir = config.TECH_ASSETS_DIR / category
    target_dir.mkdir(parents=True, exist_ok=True)
    icon_path = target_dir / f"{slug}.svg"

    if icon_path.exists():
        content = icon_path.read_text(encoding="utf-8")
        try:
            ET.fromstring(content)
            return content
        except ET.ParseError:
            logger.warning("Corrupt cached SVG at %s, re-downloading.", icon_path)

    url = f"{SIMPLE_ICONS_CDN}/{slug}"
    try:
        resp = requests.get(url, timeout=timeout, headers={"User-Agent": "github-profile-icon-manager"})
        resp.raise_for_status()
        svg_text = resp.text.strip()
        ET.fromstring(svg_text)
        icon_path.write_text(svg_text, encoding="utf-8")
        logger.info("Downloaded icon %s/%s", category, slug)
        return svg_text
    except Exception as exc:
        logger.warning("Failed to fetch icon %s (%s): %s", slug, url, exc)
        return None


def extract_inner_svg(svg_text: str) -> tuple[str, str]:
    """Extract (viewBox, inner_elements) from an SVG string, stripping <title>."""
    viewbox_match = re.search(r'viewBox="([^"]+)"', svg_text)
    viewbox = viewbox_match.group(1) if viewbox_match else "0 0 24 24"
    inner = re.sub(r"^<svg[^>]*>", "", svg_text.strip(), count=1)
    inner = re.sub(r"</svg>\s*$", "", inner, count=1)
    inner = re.sub(r"<title>.*?</title>", "", inner, flags=re.DOTALL)
    return viewbox, inner.strip()


def sync_all_icons() -> dict[str, int]:
    """Ensure all configured tech stack icons are downloaded and validated."""
    stats = {"ok": 0, "failed": 0}
    for category, group in config.TECH_STACK.items():
        for item in group["items"]:
            svg = fetch_icon_svg(category, item["slug"])
            if svg:
                stats["ok"] += 1
            else:
                stats["failed"] += 1
    return stats


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    result = sync_all_icons()
    print(f"Icon sync complete: {result}")
