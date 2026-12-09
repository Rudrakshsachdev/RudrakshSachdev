"""Central configuration for the dynamic GitHub profile generator."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "assets"
ABOUT_ASSETS_DIR = ASSETS_DIR / "about"
DATA_DIR = ROOT_DIR / "data"
STATS_FILE = DATA_DIR / "github_stats.json"
README_FILE = ROOT_DIR / "README.md"

GITHUB_USERNAME = "Rudrakshsachdev"
GITHUB_REST_API = "https://api.github.com"
GITHUB_GRAPHQL_API = "https://api.github.com/graphql"

DEVELOPER = {
    "name": "Rudraksh Sachdeva",
    "handle": "Rudrakshsachdev",
    "title": "AI/ML ENGINEER | FULL-STACK DEVELOPER",
    "degree": "B.Tech Computer Science & Engineering",
    "specialization": "Artificial Intelligence & Machine Learning",
    "university": "IILM University, Gurugram",
    "role": "Full-Stack & Service Engineer Intern at Hanku.ai",
    "portfolio": "https://rudrakshsachdeva.vercel.app/",
    "linkedin": "https://www.linkedin.com/in/rudraksh-sachdeva-a35179326/",
    "github": "https://github.com/Rudrakshsachdev",
    "interests": [
        "AI/ML",
        "Backend Engineering",
        "Full-Stack Development",
        "System Design",
        "Automation",
        "Research",
    ],
    "typing_lines": [
        "Building intelligent systems.",
        "Engineering scalable applications.",
        "Exploring AI and machine learning.",
    ],
}

PALETTE = {
    "bg": "#0D1117",
    "secondary": "#161B22",
    "border": "#30363D",
    "primary": "#38BDF8",
    "secondary_accent": "#2DD4BF",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
}

# Repositories to exclude from language aggregation (e.g., profile repo or generated repos)
EXCLUDED_LANGUAGE_REPOS = {
    "RudrakshSachdev",
    "Rudrakshsachdev",
}

# Curated featured repositories (order of preference)
FEATURED_REPOS = [
    "PromptFence",
    "DescriptAI",
    "IILM_FacultyConnect",
    "IILM_AssignFlow",
    "CoE-AI",
    "Smart-Safety-System",
]
