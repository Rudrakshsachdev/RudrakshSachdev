"""Compose README.md from cached GitHub data and custom SVG assets."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config


def select_featured_repos(repos: list[dict]) -> list[dict]:
    """Select featured repositories in configured order, falling back to top pushed repos."""
    by_name = {r["name"]: r for r in repos}
    selected: list[dict] = []
    for name in config.FEATURED_REPOS:
        if name in by_name:
            selected.append(by_name[name])
    if len(selected) < 4:
        for r in repos:
            if r not in selected and not r.get("fork"):
                selected.append(r)
            if len(selected) >= 4:
                break
    return selected[:6]


def render_featured_projects(repos: list[dict]) -> str:
    selected = select_featured_repos(repos)
    rows = []
    for i in range(0, len(selected), 2):
        pair = selected[i : i + 2]
        cells = []
        for r in pair:
            name = r["name"]
            url = r["url"]
            desc = r["description"] or "Engineering project built with modern tooling."
            lang = r["language"] or "Multi-language"
            stars = r["stars"]
            cells.append(
                f"""    <td width="50%" valign="top">
      <a href="{url}"><strong>{name}</strong></a><br/>
      <sub>{desc}</sub><br/><br/>
      <code>{lang}</code> &nbsp;|&nbsp; &#9733; {stars}
    </td>"""
            )
        if len(cells) == 1:
            cells.append('    <td width="50%"></td>')
        rows.append("  <tr>\n" + "\n".join(cells) + "\n  </tr>")
    return "<table>\n" + "\n".join(rows) + "\n</table>"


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

    featured_table = render_featured_projects(repos)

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

- **Full-Stack Engineering** — Architecting end-to-end web applications with clean APIs and responsive interfaces.
- **AI/ML Applications** — Building applied machine learning, deep learning, and agentic AI workflows.
- **Backend Architecture** — Designing modular REST services, authentication pipelines, and data-intensive backends.
- **Scalable Systems** — Optimizing performance, reliability, and deployment automation.
- **Developer Tooling** — Creating automation scripts, security testing labs, and internal engineering tools.

---

## Tech Stack

<table>
  <tr>
    <td width="18%"><strong>Languages</strong></td>
    <td>
      <img src="https://img.shields.io/badge/Python-0D1117?style=flat-square&logo=python&logoColor=38BDF8" alt="Python"/>
      <img src="https://img.shields.io/badge/Java-0D1117?style=flat-square&logo=openjdk&logoColor=38BDF8" alt="Java"/>
      <img src="https://img.shields.io/badge/JavaScript-0D1117?style=flat-square&logo=javascript&logoColor=38BDF8" alt="JavaScript"/>
      <img src="https://img.shields.io/badge/TypeScript-0D1117?style=flat-square&logo=typescript&logoColor=38BDF8" alt="TypeScript"/>
      <img src="https://img.shields.io/badge/SQL-0D1117?style=flat-square&logo=postgresql&logoColor=38BDF8" alt="SQL"/>
    </td>
  </tr>
  <tr>
    <td><strong>Frontend</strong></td>
    <td>
      <img src="https://img.shields.io/badge/React-0D1117?style=flat-square&logo=react&logoColor=2DD4BF" alt="React"/>
      <img src="https://img.shields.io/badge/Next.js-0D1117?style=flat-square&logo=nextdotjs&logoColor=2DD4BF" alt="Next.js"/>
      <img src="https://img.shields.io/badge/HTML5-0D1117?style=flat-square&logo=html5&logoColor=2DD4BF" alt="HTML5"/>
      <img src="https://img.shields.io/badge/CSS3-0D1117?style=flat-square&logo=css3&logoColor=2DD4BF" alt="CSS3"/>
    </td>
  </tr>
  <tr>
    <td><strong>Backend</strong></td>
    <td>
      <img src="https://img.shields.io/badge/FastAPI-0D1117?style=flat-square&logo=fastapi&logoColor=38BDF8" alt="FastAPI"/>
      <img src="https://img.shields.io/badge/Node.js-0D1117?style=flat-square&logo=nodedotjs&logoColor=38BDF8" alt="Node.js"/>
      <img src="https://img.shields.io/badge/Django-0D1117?style=flat-square&logo=django&logoColor=38BDF8" alt="Django"/>
    </td>
  </tr>
  <tr>
    <td><strong>AI / ML</strong></td>
    <td>
      <img src="https://img.shields.io/badge/PyTorch-0D1117?style=flat-square&logo=pytorch&logoColor=2DD4BF" alt="PyTorch"/>
      <img src="https://img.shields.io/badge/TensorFlow-0D1117?style=flat-square&logo=tensorflow&logoColor=2DD4BF" alt="TensorFlow"/>
      <img src="https://img.shields.io/badge/Scikit--learn-0D1117?style=flat-square&logo=scikitlearn&logoColor=2DD4BF" alt="Scikit-learn"/>
    </td>
  </tr>
  <tr>
    <td><strong>Databases</strong></td>
    <td>
      <img src="https://img.shields.io/badge/PostgreSQL-0D1117?style=flat-square&logo=postgresql&logoColor=38BDF8" alt="PostgreSQL"/>
      <img src="https://img.shields.io/badge/MongoDB-0D1117?style=flat-square&logo=mongodb&logoColor=38BDF8" alt="MongoDB"/>
      <img src="https://img.shields.io/badge/Supabase-0D1117?style=flat-square&logo=supabase&logoColor=38BDF8" alt="Supabase"/>
    </td>
  </tr>
  <tr>
    <td><strong>Tools</strong></td>
    <td>
      <img src="https://img.shields.io/badge/Git-0D1117?style=flat-square&logo=git&logoColor=2DD4BF" alt="Git"/>
      <img src="https://img.shields.io/badge/GitHub-0D1117?style=flat-square&logo=github&logoColor=2DD4BF" alt="GitHub"/>
      <img src="https://img.shields.io/badge/Docker-0D1117?style=flat-square&logo=docker&logoColor=2DD4BF" alt="Docker"/>
      <img src="https://img.shields.io/badge/Linux-0D1117?style=flat-square&logo=linux&logoColor=2DD4BF" alt="Linux"/>
      <img src="https://img.shields.io/badge/Postman-0D1117?style=flat-square&logo=postman&logoColor=2DD4BF" alt="Postman"/>
    </td>
  </tr>
</table>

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

```bash
$ whoami
{dev['name']} — {dev['role']}

$ current_focus
AI/ML Systems | Backend Architecture | Full-Stack Engineering

$ tech_stack
Python, TypeScript, Java, FastAPI, React, Next.js, PyTorch, PostgreSQL, Docker

$ github_status
repos={public_repos} | stars={total_stars} | commits={commits_str} | synced={updated_date}
```

---

## Connect With Me

<p align="left">
  <a href="{dev['github']}"><img src="https://img.shields.io/badge/GitHub-0D1117?style=for-the-badge&logo=github&logoColor=38BDF8" alt="GitHub"/></a>
  <a href="{dev['linkedin']}"><img src="https://img.shields.io/badge/LinkedIn-0D1117?style=for-the-badge&logo=linkedin&logoColor=2DD4BF" alt="LinkedIn"/></a>
  <a href="{dev['portfolio']}"><img src="https://img.shields.io/badge/Portfolio-0D1117?style=for-the-badge&logo=vercel&logoColor=38BDF8" alt="Portfolio"/></a>
</p>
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
