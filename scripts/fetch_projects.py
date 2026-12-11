"""Fetch and cache detailed metadata for featured GitHub repositories."""

from __future__ import annotations

import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

PROJECT_PROFILES = [
    {
        "name": "PromptFence",
        "slug": "promptfence",
        "category": "AI / ML",
        "spotlight": True,
        "tagline": "AI Application Security Testing Lab & LLM Firewall Sandbox",
        "problem": "LLM applications are vulnerable to prompt injection, jailbreaks, and unsafe tool-use boundaries.",
        "solution": "Built an automated red-teaming and evaluation sandbox with TypeScript UI, FastAPI backend, and containerized test runners.",
        "tech_stack": ["typescript", "python", "fastapi", "docker"],
        "architecture": [
            "Test Suite UI",
            "FastAPI Runner",
            "Prompt Mutator",
            "Target LLM",
            "Security Report",
        ],
    },
    {
        "name": "DescriptAI",
        "slug": "descriptai",
        "category": "AI / ML",
        "spotlight": False,
        "tagline": "Deep Learning E-Commerce Product Description Generator",
        "problem": "Manual product copywriting is slow and often lacks factual consistency with structured technical specs.",
        "solution": "Engineered an end-to-end neural text generation pipeline translating structured attributes into grounded descriptions.",
        "tech_stack": ["python", "pytorch", "typescript", "docker"],
        "architecture": [
            "Spec Input",
            "Preprocessing",
            "PyTorch Model",
            "Postprocessing",
            "Product Copy",
        ],
    },
    {
        "name": "IILM_FacultyConnect",
        "slug": "faculty-connect",
        "category": "Full-Stack",
        "spotlight": False,
        "tagline": "Role-Based University Faculty & Student Engagement Portal",
        "problem": "Campus academic consultations and faculty scheduling lacked a unified digital queue and role-based workflow.",
        "solution": "Architected a full-stack portal with role-based dashboards, authentication, and appointment scheduling pipelines.",
        "tech_stack": ["python", "django", "javascript", "html5"],
        "architecture": [
            "Web Client",
            "Auth & RBAC",
            "Django Views",
            "Scheduler",
            "Database",
        ],
    },
    {
        "name": "IILM_AssignFlow",
        "slug": "assignflow",
        "category": "Full-Stack",
        "spotlight": False,
        "tagline": "Academic Assignment Workflow & Submission Automation Platform",
        "problem": "Tracking assignment distribution, student submissions, and grading records manually creates administrative overhead.",
        "solution": "Built a deployed React + Python platform automating task lifecycle, submission tracking, and faculty review.",
        "tech_stack": ["react", "javascript", "python", "css"],
        "architecture": [
            "React UI",
            "REST API",
            "Auth Layer",
            "Workflow Engine",
            "Storage",
        ],
    },
    {
        "name": "CoE-AI",
        "slug": "coe-ai",
        "category": "Full-Stack",
        "spotlight": False,
        "tagline": "Centre of Excellence in AI & Aignite Community Platform",
        "problem": "Student engineering chapters needed a central hub for symposia, workshops, and project showcases.",
        "solution": "Developed a modular React + Vite web application showcasing technical events, initiatives, and community projects.",
        "tech_stack": ["react", "vite", "javascript", "css"],
        "architecture": [
            "Vite Bundle",
            "React Router",
            "UI Components",
            "Event Data",
            "Static Host",
        ],
    },
    {
        "name": "Smart-Safety-System",
        "slug": "smart-safety",
        "category": "Research",
        "spotlight": False,
        "tagline": "Arduino IoT Fire & Gas Hazard Detection with Bluetooth Alerts",
        "problem": "Residential and industrial spaces require low-latency local hazard detection with immediate wireless alerting.",
        "solution": "Programmed an embedded C++ controller integrating MQ-135 gas and IR flame sensors with buzzer and Bluetooth alerts.",
        "tech_stack": ["linux", "git"],
        "architecture": [
            "MQ-135 & IR",
            "Arduino MCU",
            "Threshold Logic",
            "Buzzer/OLED",
            "Bluetooth Alert",
        ],
    },
]


def _headers() -> dict[str, str]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "rudraksh-project-fetcher"}
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def get_repository_metadata(owner: str, repo_name: str, session: requests.Session) -> dict[str, Any] | None:
    url = f"{config.GITHUB_REST_API}/repos/{owner}/{repo_name}"
    resp = session.get(url, timeout=12)
    if resp.status_code == 404:
        logger.warning("Repository %s/%s not found (404).", owner, repo_name)
        return None
    if resp.status_code == 403 and resp.headers.get("X-RateLimit-Remaining") == "0":
        raise RuntimeError("GitHub API rate limit exceeded.")
    resp.raise_for_status()
    return resp.json()


def get_repository_languages(owner: str, repo_name: str, session: requests.Session) -> dict[str, int]:
    url = f"{config.GITHUB_REST_API}/repos/{owner}/{repo_name}/languages"
    resp = session.get(url, timeout=12)
    if resp.status_code == 200:
        return resp.json()
    return {}


def get_repository_activity(meta: dict[str, Any]) -> dict[str, Any]:
    return {
        "stars": int(meta.get("stargazers_count", 0)),
        "forks": int(meta.get("forks_count", 0)),
        "open_issues": int(meta.get("open_issues_count", 0)),
        "pushed_at": (meta.get("pushed_at") or "")[:10],
        "primary_language": meta.get("language") or "Multi-language",
    }


def fetch_featured_repositories() -> list[dict[str, Any]]:
    session = requests.Session()
    session.headers.update(_headers())

    fallback_by_name: dict[str, dict[str, Any]] = {}
    if config.STATS_FILE.exists():
        stats_data = json.loads(config.STATS_FILE.read_text(encoding="utf-8"))
        fallback_by_name = {r["name"]: r for r in stats_data.get("repositories", [])}

    results: list[dict[str, Any]] = []
    for proj in PROJECT_PROFILES:
        name = proj["name"]
        entry = dict(proj)
        entry["url"] = f"https://github.com/{config.GITHUB_USERNAME}/{name}"
        entry["homepage"] = ""
        entry["languages"] = {}
        entry["activity"] = {
            "stars": 0,
            "forks": 0,
            "open_issues": 0,
            "pushed_at": "",
            "primary_language": "Multi-language",
        }

        try:
            meta = get_repository_metadata(config.GITHUB_USERNAME, name, session)
            if meta:
                entry["url"] = meta.get("html_url", entry["url"])
                entry["homepage"] = meta.get("homepage") or ""
                entry["activity"] = get_repository_activity(meta)
                entry["languages"] = get_repository_languages(config.GITHUB_USERNAME, name, session)
        except Exception as exc:
            logger.warning("API fallback for %s: %s", name, exc)
            fb = fallback_by_name.get(name)
            if fb:
                entry["url"] = fb.get("url", entry["url"])
                entry["homepage"] = fb.get("homepage") or ""
                entry["activity"] = {
                    "stars": fb.get("stars", 0),
                    "forks": fb.get("forks", 0),
                    "open_issues": 0,
                    "pushed_at": (fb.get("pushed_at") or "")[:10],
                    "primary_language": fb.get("language") or "Multi-language",
                }

        results.append(entry)

    return results


def main() -> int:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    try:
        projects = fetch_featured_repositories()
    except Exception as exc:
        logger.error("Failed to fetch featured projects: %s", exc)
        return 0 if config.FEATURED_PROJECTS_FILE.exists() else 1

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "username": config.GITHUB_USERNAME,
        "projects": projects,
    }
    config.FEATURED_PROJECTS_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    logger.info("Saved %d featured projects to %s", len(projects), config.FEATURED_PROJECTS_FILE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
