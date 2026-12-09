"""Fetch GitHub profile, repository, language, and contribution data."""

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

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


class GitHubClient:
    """Wrapper around GitHub REST and GraphQL APIs with rate-limit handling."""

    def __init__(self, username: str, token: str | None = None, timeout: int = 15) -> None:
        self.username = username
        self.token = token
        self.timeout = timeout
        self.session = requests.Session()
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": f"{username}-profile-generator",
        }
        if token:
            headers["Authorization"] = f"Bearer {token}"
        self.session.headers.update(headers)

    def get_rest(self, path: str, params: dict[str, Any] | None = None) -> Any:
        url = f"{config.GITHUB_REST_API}{path}"
        resp = self.session.get(url, params=params, timeout=self.timeout)
        if resp.status_code == 403 and resp.headers.get("X-RateLimit-Remaining") == "0":
            reset_ts = resp.headers.get("X-RateLimit-Reset", "unknown")
            raise RuntimeError(f"GitHub REST API rate limit exceeded (resets at {reset_ts}).")
        resp.raise_for_status()
        return resp.json()

    def post_graphql(self, query: str, variables: dict[str, Any]) -> dict[str, Any]:
        if not self.token:
            raise RuntimeError("GITHUB_TOKEN is required for GitHub GraphQL API.")
        resp = self.session.post(
            config.GITHUB_GRAPHQL_API,
            json={"query": query, "variables": variables},
            timeout=self.timeout,
        )
        resp.raise_for_status()
        payload = resp.json()
        if "errors" in payload:
            raise RuntimeError(f"GraphQL errors: {payload['errors']}")
        return payload["data"]


def compute_streaks(days: list[dict[str, Any]]) -> tuple[int, int]:
    """Return (current_streak, longest_streak) from chronological contribution days."""
    if not days:
        return 0, 0

    longest = 0
    running = 0
    for day in days:
        if day.get("contributionCount", 0) > 0:
            running += 1
            if running > longest:
                longest = running
        else:
            running = 0

    # Current streak: count backwards from most recent day (allow today to be 0 if yesterday > 0)
    current = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx].get("contributionCount", 0) == 0:
        idx -= 1
    while idx >= 0 and days[idx].get("contributionCount", 0) > 0:
        current += 1
        idx -= 1

    return current, longest


def fetch_graphql_contributions(client: GitHubClient) -> dict[str, Any] | None:
    """Fetch contribution calendar, commits, PRs, and issues via GraphQL."""
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                color
              }
            }
          }
        }
        pullRequests(states: [OPEN, CLOSED, MERGED]) {
          totalCount
        }
        issues(states: [OPEN, CLOSED]) {
          totalCount
        }
      }
    }
    """
    try:
        data = client.post_graphql(query, {"login": client.username})
    except Exception as exc:
        logger.warning("GraphQL fetch skipped/failed: %s", exc)
        return None

    user = data.get("user") or {}
    contrib = user.get("contributionsCollection") or {}
    calendar = contrib.get("contributionCalendar") or {}
    weeks = calendar.get("weeks") or []

    days: list[dict[str, Any]] = []
    for week in weeks:
        days.extend(week.get("contributionDays") or [])

    monthly: dict[str, int] = {}
    for day in days:
        month_key = day["date"][:7]
        monthly[month_key] = monthly.get(month_key, 0) + day.get("contributionCount", 0)

    current_streak, longest_streak = compute_streaks(days)

    return {
        "total_contributions": calendar.get("totalContributions", 0),
        "total_commits": contrib.get("totalCommitContributions", 0),
        "total_prs": (user.get("pullRequests") or {}).get(
            "totalCount", contrib.get("totalPullRequestContributions", 0)
        ),
        "total_issues": (user.get("issues") or {}).get(
            "totalCount", contrib.get("totalIssueContributions", 0)
        ),
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "monthly_contributions": monthly,
        "weeks": weeks,
        "source": "graphql",
    }


def fetch_all_repos(client: GitHubClient) -> list[dict[str, Any]]:
    """Fetch all public repositories for the user."""
    repos: list[dict[str, Any]] = []
    page = 1
    while True:
        batch = client.get_rest(
            f"/users/{client.username}/repos",
            params={"per_page": 100, "page": page, "sort": "pushed", "type": "owner"},
        )
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def aggregate_languages(client: GitHubClient, repos: list[dict[str, Any]]) -> dict[str, int]:
    """Aggregate language byte counts across non-fork, non-excluded repositories."""
    totals: dict[str, int] = {}
    for repo in repos:
        if repo.get("fork") or repo.get("name") in config.EXCLUDED_LANGUAGE_REPOS:
            continue
        lang = repo.get("language")
        # Use /languages endpoint when authenticated; fallback to primary language size
        if client.token:
            try:
                langs = client.get_rest(f"/repos/{client.username}/{repo['name']}/languages")
                for name, byte_count in langs.items():
                    totals[name] = totals.get(name, 0) + int(byte_count)
                continue
            except Exception as exc:
                logger.debug("Language fetch failed for %s: %s", repo["name"], exc)
        if lang:
            totals[lang] = totals.get(lang, 0) + max(int(repo.get("size", 1)) * 1024, 1024)
    return dict(sorted(totals.items(), key=lambda item: item[1], reverse=True))


def build_stats_payload(client: GitHubClient) -> dict[str, Any]:
    """Collect and structure all GitHub statistics."""
    user = client.get_rest(f"/users/{client.username}")
    repos = fetch_all_repos(client)
    non_fork_repos = [r for r in repos if not r.get("fork")]

    total_stars = sum(int(r.get("stargazers_count", 0)) for r in non_fork_repos)
    total_forks = sum(int(r.get("forks_count", 0)) for r in non_fork_repos)
    languages = aggregate_languages(client, repos)

    graphql_data = fetch_graphql_contributions(client)
    if graphql_data is None:
        graphql_data = {
            "total_contributions": None,
            "total_commits": None,
            "total_prs": None,
            "total_issues": None,
            "current_streak": None,
            "longest_streak": None,
            "monthly_contributions": {},
            "weeks": [],
            "source": "rest_only",
        }

    repo_summaries = [
        {
            "name": r["name"],
            "description": r.get("description") or "",
            "url": r["html_url"],
            "homepage": r.get("homepage") or "",
            "language": r.get("language") or "Unknown",
            "stars": int(r.get("stargazers_count", 0)),
            "forks": int(r.get("forks_count", 0)),
            "pushed_at": r.get("pushed_at"),
            "created_at": r.get("created_at"),
            "fork": bool(r.get("fork")),
        }
        for r in non_fork_repos
    ]

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "username": client.username,
        "profile": {
            "name": user.get("name") or config.DEVELOPER["name"],
            "public_repos": int(user.get("public_repos", len(repos))),
            "own_repos": len(non_fork_repos),
            "followers": int(user.get("followers", 0)),
            "following": int(user.get("following", 0)),
            "total_stars": total_stars,
            "total_forks": total_forks,
        },
        "contributions": graphql_data,
        "languages": languages,
        "repositories": repo_summaries,
    }


def main() -> int:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")
    client = GitHubClient(config.GITHUB_USERNAME, token=token)

    try:
        payload = build_stats_payload(client)
    except Exception as exc:
        logger.error("Failed to fetch GitHub data: %s", exc)
        if config.STATS_FILE.exists():
            logger.info("Keeping existing cached data at %s", config.STATS_FILE)
            return 0
        return 1

    config.STATS_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    logger.info("Saved GitHub stats to %s", config.STATS_FILE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
