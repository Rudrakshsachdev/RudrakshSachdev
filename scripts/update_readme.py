"""Compose README.md from cached GitHub data and custom SVG assets."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config


def generate_featured_projects_section() -> str:
    if not config.FEATURED_PROJECTS_FILE.exists():
        return "<sub>Featured projects data not yet generated.</sub>"
    data = json.loads(config.FEATURED_PROJECTS_FILE.read_text(encoding="utf-8"))
    projects = data.get("projects", [])
    spotlight = next((p for p in projects if p.get("spotlight")), None)
    others = [p for p in projects if not p.get("spotlight")]

    parts = [
        '<div align="center">',
        '  <a href="#featured-projects"><img src="https://img.shields.io/badge/All_Projects-161B22?style=flat-square" alt="All Projects"/></a>',
        '  <a href="#ai--ml-projects"><img src="https://img.shields.io/badge/AI_%2F_ML-161B22?style=flat-square" alt="AI / ML"/></a>',
        '  <a href="#full-stack-projects"><img src="https://img.shields.io/badge/Full--Stack-161B22?style=flat-square" alt="Full-Stack"/></a>',
        '  <a href="#research--iot"><img src="https://img.shields.io/badge/Research_%2F_IoT-161B22?style=flat-square" alt="Research"/></a>',
        '</div>',
        "",
    ]

    if spotlight:
        s_slug = spotlight["slug"]
        s_url = spotlight["url"]
        parts.append(
            f"""<div align="center">
  <a href="{s_url}"><img src="assets/projects/{s_slug}.svg" alt="{spotlight['name']} Spotlight" width="100%"/></a>
</div>

<details>
  <summary>View {spotlight['name']} Architecture &amp; Links</summary>
  <br/>
  <div align="center">
    <img src="assets/architecture/{s_slug}-architecture.svg" alt="{spotlight['name']} Architecture" width="100%"/>
  </div>
  <p align="center">
    <a href="{s_url}">View Repository</a>
  </p>
</details>"""
        )

    rows = []
    for i in range(0, len(others), 2):
        pair = others[i : i + 2]
        cells = []
        for p_item in pair:
            slug = p_item["slug"]
            url = p_item["url"]
            demo = f' &nbsp;·&nbsp; <a href="{p_item["homepage"]}">Live Demo</a>' if p_item.get("homepage") else ""
            cells.append(
                f"""    <td width="50%" valign="top">
      <a href="{url}"><img src="assets/projects/{slug}.svg" alt="{p_item['name']}" width="100%"/></a>
      <details>
        <summary>Architecture &amp; Links</summary>
        <img src="assets/architecture/{slug}-architecture.svg" alt="{p_item['name']} Architecture" width="100%"/>
        <p><a href="{url}">View Repository</a>{demo}</p>
      </details>
    </td>"""
            )
        if len(cells) == 1:
            cells.append('    <td width="50%"></td>')
        rows.append("  <tr>\n" + "\n".join(cells) + "\n  </tr>")

    parts.append("<table>\n" + "\n".join(rows) + "\n</table>")
    return "\n\n".join(parts)


def render_focus_links() -> str:
    links = [
        f'<a href="{c["repo_url"]}"><code>{c["repo_label"]}</code></a>'
        for c in config.FOCUS_CARDS
    ]
    return " &nbsp;·&nbsp; ".join(links)


def render_tech_stack_section() -> str:
    nav_items = [
        ("Languages", "#programming-languages", "38BDF8"),
        ("Frontend", "#frontend-development", "2DD4BF"),
        ("Backend", "#backend-development", "38BDF8"),
        ("AI / ML", "#ai--machine-learning", "2DD4BF"),
        ("Databases", "#databases--storage", "38BDF8"),
        ("Tools", "#developer-tools--infrastructure", "2DD4BF"),
    ]
    nav_html = "\n".join(
        f'  <a href="{anchor}"><img src="https://img.shields.io/badge/{label.replace(" ", "_")}-161B22?style=flat-square" alt="{label}"/></a>'
        for label, anchor, _ in nav_items
    )

    blocks = []
    for cat_key, group in config.TECH_STACK.items():
        doc_links = " &nbsp;·&nbsp; ".join(
            f'<a href="{item["url"]}">{item["name"]}</a>'
            for item in group["items"]
        )
        blocks.append(
            f"""### {group['label']}

<div align="center">
  <img src="assets/tech/{cat_key}.svg" alt="{group['label']}" width="100%"/>
</div>

<sub>Docs: {doc_links}</sub>"""
        )

    categories_md = "\n\n".join(blocks)
    return f"""<div align="center">
{nav_html}
</div>

<br/>

<div align="center">
  <img src="assets/tech-stack.svg" alt="Technology Ecosystem Overview" width="100%"/>
</div>

<details>
  <summary>Browse by Category &amp; Official Documentation</summary>
  <br/>

{categories_md}

</details>"""


def build_readme(data: dict) -> str:
    dev = config.DEVELOPER
    profile = data.get("profile", {})
    contrib = data.get("contributions", {})
    repos = data.get("repositories", [])
    updated_date = (data.get("generated_at") or "")[:10]

    public_repos = profile.get("public_repos", 0)
    total_stars = profile.get("total_stars", 0)
    total_commits = contrib.get("total_commits")
    commits_str = f"{total_commits:,}" if total_commits is not None else "Pending token"

    featured_table = generate_featured_projects_section()
    focus_links = render_focus_links()
    tech_stack_md = render_tech_stack_section()

    return f"""<div align="center">
  <img src="assets/header.svg" alt="{dev['name']} - {dev['title']}" width="100%"/>
</div>

<br/>

## About Me

<div align="center">
  <a href="#about-me"><img src="https://img.shields.io/badge/About-0D1117?style=flat-square&logo=gnubash&logoColor=38BDF8" alt="About"/></a>
  <a href="#current-focus"><img src="https://img.shields.io/badge/Current_Role-0D1117?style=flat-square&logo=briefcase&logoColor=2DD4BF" alt="Current Role"/></a>
  <a href="#tech-stack"><img src="https://img.shields.io/badge/Tech_Stack-0D1117?style=flat-square&logo=stackblitz&logoColor=38BDF8" alt="Tech Stack"/></a>
  <a href="#featured-projects"><img src="https://img.shields.io/badge/Projects-0D1117?style=flat-square&logo=git&logoColor=2DD4BF" alt="Projects"/></a>
  <a href="#connect-with-me"><img src="https://img.shields.io/badge/Contact-0D1117?style=flat-square&logo=protonmail&logoColor=38BDF8" alt="Contact"/></a>
</div>

<br/>

<div align="center">
  <img src="assets/about/terminal.svg" alt="Interactive Developer Terminal" width="100%"/>
  <br/><br/>
  <img src="assets/about/profile_cards.svg" alt="Developer Identity Cards" width="100%"/>
  <br/><br/>
  <a href="{dev['github']}"><img src="assets/about/developer_status.svg" alt="Developer Status" width="100%"/></a>
</div>

<p align="center">
  <a href="{dev['github']}">GitHub Profile</a> &nbsp;·&nbsp; <a href="{dev['portfolio']}">Developer Portfolio</a>
</p>

---

## Current Focus

<div align="center">
  <img src="assets/current-focus.svg" alt="Current Focus Engineering Dashboard" width="100%"/>
</div>

<p align="center">
  <sub>Active Repositories: {focus_links}</sub>
</p>

---

## Tech Stack

{tech_stack_md}

---

## GitHub Activity

<div align="center">
  <img src="assets/stats.svg" alt="GitHub Statistics Dashboard" width="100%"/>
  <br/><br/>
  <img src="assets/contributions.svg" alt="52-Week Contribution Heatmap" width="100%"/>
  <br/><br/>
  <img src="assets/activity.svg" alt="Monthly Contribution Activity" width="100%"/>
  <br/><br/>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Rudrakshsachdev/Rudrakshsachdev/output/github-contribution-grid-snake-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Rudrakshsachdev/Rudrakshsachdev/output/github-contribution-grid-snake.svg">
    <img alt="GitHub Contribution Snake" src="https://raw.githubusercontent.com/Rudrakshsachdev/Rudrakshsachdev/output/github-contribution-grid-snake-dark.svg" width="100%"/>
  </picture>
</div>

<sub>Metrics and SVG visualizations are refreshed every 6 hours via GitHub Actions (not instant real-time). Last snapshot: {updated_date}.</sub>

---

## Language Analytics

<div align="center">
  <img src="assets/languages.svg" alt="Language Distribution Donut Chart" width="680"/>
</div>

<details>
  <summary>Calculation Method</summary>
  <p>Language distribution is computed by aggregating byte counts across all non-fork public repositories owned by <code>{dev['handle']}</code>, excluding the profile repository itself.</p>
</details>

---

## Featured Projects

{featured_table}

---

## Developer Terminal

<div align="center">
  <img src="assets/terminal/developer-terminal.svg" alt="Interactive Developer Terminal" width="100%"/>
</div>

<p align="center">
  <a href="{dev['github']}"><code>github --profile</code> &rarr; Open GitHub Profile</a> &nbsp;&middot;&nbsp;
  <a href="{dev['portfolio']}"><code>portfolio --open</code> &rarr; Open Portfolio</a> &nbsp;&middot;&nbsp;
  <a href="{dev['linkedin']}"><code>linkedin --connect</code> &rarr; Open LinkedIn</a>
</p>

---

## Connect With Me

### LET'S BUILD SOMETHING MEANINGFUL

<sub>Interested in engineering challenges, intelligent systems, and building useful software. Always open to meaningful technical conversations and collaboration.</sub>

<br/><br/>

<table>
  <tr>
    <td width="33%" align="center">
      <a href="{dev['github']}"><img src="assets/contact/github.svg" alt="GitHub" width="100%"/></a>
    </td>
    <td width="33%" align="center">
      <a href="{dev['linkedin']}"><img src="assets/contact/linkedin.svg" alt="LinkedIn" width="100%"/></a>
    </td>
    <td width="33%" align="center">
      <a href="{dev['portfolio']}"><img src="assets/contact/portfolio.svg" alt="Portfolio" width="100%"/></a>
    </td>
  </tr>
</table>

<br/>

<div align="center">
  <img src="assets/footer/profile-footer.svg" alt="Profile Footer" width="100%"/>
</div>
"""


def main() -> int:
    if not config.STATS_FILE.exists():
        print(f"Missing {config.STATS_FILE}. Run fetch_github_data.py first.", file=sys.stderr)
        return 1
    data = json.loads(config.STATS_FILE.read_text(encoding="utf-8"))
    config.README_FILE.write_text(build_readme(data), encoding="utf-8")
    print(f"Updated {config.README_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
