# GitHub Actions Automation Setup

This repository updates its dynamic GitHub Profile README (`README.md`) and custom SVG analytics (`assets/*.svg`) **entirely through GitHub Actions**—no external server, VPS, or cloud hosting is required.

## How Automatic Updates Work

The workflow [`.github/workflows/update-profile.yml`](.github/workflows/update-profile.yml) runs on GitHub-hosted Ubuntu runners (`ubuntu-latest`) with Python `3.11`:

1. Fetches profile, repository, language, and GraphQL contribution data via `scripts/fetch_github_data.py` into `data/github_stats.json`.
2. Regenerates all custom SVGs (`assets/header.svg`, `assets/stats.svg`, `assets/contributions.svg`, `assets/activity.svg`, `assets/languages.svg`).
3. Rebuilds `README.md` via `scripts/update_readme.py`.
4. Validates that all generated SVGs are well-formed XML and referenced in `README.md`.
5. Commits and pushes changes **only if** `data/github_stats.json`, `assets/`, or `README.md` actually changed.

> **Scheduled vs. Real-Time:** Statistics and charts are **scheduled snapshots** refreshed every **6 hours (UTC)** (`0 */6 * * *`), not instant real-time counters.

## Triggers

- **Scheduled:** Every 6 hours UTC (`0 */6 * * *`). Note that GitHub Actions cron schedules may experience slight queuing delays during peak hours.
- **Manual:** Go to **Actions → Update Dynamic GitHub Profile → Run workflow**.
- **Push:** Automatically runs on pushes to `main` that modify `scripts/**`, `config.py`, `requirements.txt`, or `.github/workflows/update-profile.yml`. Automated bot commits include `[skip ci]` to prevent recursive loops.

## Required Repository Permissions & Secrets

- **Permissions:** The workflow declares `contents: write` to push updated assets and `README.md`.
  - In your repository, verify **Settings → Actions → General → Workflow permissions** is set to **Read and write permissions**.
- **Secrets:** Uses the built-in `${{ secrets.GITHUB_TOKEN }}` automatically provided by GitHub Actions. No extra personal access token or external secret is required for public profile data.

## Troubleshooting

- **Permission denied on `git push`:** Enable **Read and write permissions** under **Settings → Actions → General → Workflow permissions**.
- **API rate limit or network error:** `scripts/fetch_github_data.py` logs the error and preserves the last valid `data/github_stats.json` so existing SVGs are not overwritten with broken data.
- **SVG not updating:** Check the **Actions** tab logs for the **Verify generated outputs and SVG XML validity** step.
