"""Central configuration for the dynamic GitHub profile generator."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "assets"
ABOUT_ASSETS_DIR = ASSETS_DIR / "about"
TECH_ASSETS_DIR = ASSETS_DIR / "tech"
PROJECTS_ASSETS_DIR = ASSETS_DIR / "projects"
ARCH_ASSETS_DIR = ASSETS_DIR / "architecture"
TERMINAL_ASSETS_DIR = ASSETS_DIR / "terminal"
CONTACT_ASSETS_DIR = ASSETS_DIR / "contact"
FOOTER_ASSETS_DIR = ASSETS_DIR / "footer"
DATA_DIR = ROOT_DIR / "data"
STATS_FILE = DATA_DIR / "github_stats.json"
FEATURED_PROJECTS_FILE = DATA_DIR / "featured_projects.json"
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

FOCUS_CARDS = [
    {
        "title": "Full-Stack Engineering",
        "description": "Building scalable applications, improving backend architecture, and engineering production-oriented full-stack systems.",
        "technologies": ["React", "Next.js", "FastAPI", "Node.js", "PostgreSQL"],
        "repo_label": "IILM_AssignFlow",
        "repo_url": "https://github.com/Rudrakshsachdev/IILM_AssignFlow",
        "accent": "primary",
        "icon": "layers",
    },
    {
        "title": "Artificial Intelligence & Machine Learning",
        "description": "Exploring intelligent systems, machine learning workflows, model integration, and practical AI applications.",
        "technologies": ["Python", "PyTorch", "Scikit-learn", "TensorFlow"],
        "repo_label": "DescriptAI",
        "repo_url": "https://github.com/Rudrakshsachdev/DescriptAI",
        "accent": "secondary_accent",
        "icon": "cpu",
    },
    {
        "title": "Backend & System Design",
        "description": "Working on API architecture, database design, authentication, testing, and scalable backend systems.",
        "technologies": ["Python", "Java", "PostgreSQL", "Docker"],
        "repo_label": "FastAPI-Backend",
        "repo_url": "https://github.com/Rudrakshsachdev/FastAPI-Backend",
        "accent": "primary",
        "icon": "server",
    },
    {
        "title": "Research & Developer Tooling",
        "description": "Exploring research-oriented engineering, automation, developer productivity, and reliable software workflows.",
        "technologies": ["Python", "Git", "GitHub", "Automation"],
        "repo_label": "PromptFence",
        "repo_url": "https://github.com/Rudrakshsachdev/PromptFence",
        "accent": "secondary_accent",
        "icon": "terminal",
    },
]

CURRENTLY_EXPLORING = [
    "Production-grade AI applications",
    "Scalable backend architecture",
    "System design",
    "Machine learning engineering",
]

TECH_STACK = {
    "languages": {
        "label": "Programming Languages",
        "anchor": "programming-languages",
        "items": [
            {"name": "Python", "slug": "python", "color": "#3776AB", "url": "https://docs.python.org/3/"},
            {"name": "Java", "slug": "openjdk", "color": "#ED8B00", "url": "https://docs.oracle.com/en/java/"},
            {"name": "JavaScript", "slug": "javascript", "color": "#F7DF1E", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript"},
            {"name": "TypeScript", "slug": "typescript", "color": "#3178C6", "url": "https://www.typescriptlang.org/docs/"},
            {"name": "HTML5", "slug": "html5", "color": "#E34F26", "url": "https://developer.mozilla.org/en-US/docs/Web/HTML"},
            {"name": "CSS3", "slug": "css", "color": "#1572B6", "url": "https://developer.mozilla.org/en-US/docs/Web/CSS"},
        ],
    },
    "frontend": {
        "label": "Frontend Development",
        "anchor": "frontend-development",
        "items": [
            {"name": "React", "slug": "react", "color": "#61DAFB", "url": "https://react.dev/"},
            {"name": "Next.js", "slug": "nextdotjs", "color": "#F8FAFC", "url": "https://nextjs.org/docs"},
            {"name": "Tailwind CSS", "slug": "tailwindcss", "color": "#06B6D4", "url": "https://tailwindcss.com/docs"},
            {"name": "Vite", "slug": "vite", "color": "#646CFF", "url": "https://vite.dev/guide/"},
        ],
    },
    "backend": {
        "label": "Backend Development",
        "anchor": "backend-development",
        "items": [
            {"name": "FastAPI", "slug": "fastapi", "color": "#009688", "url": "https://fastapi.tiangolo.com/"},
            {"name": "Node.js", "slug": "nodedotjs", "color": "#5FA04E", "url": "https://nodejs.org/docs/latest/api/"},
            {"name": "Express.js", "slug": "express", "color": "#F8FAFC", "url": "https://expressjs.com/"},
            {"name": "Django", "slug": "django", "color": "#44B78B", "url": "https://docs.djangoproject.com/"},
        ],
    },
    "ai_ml": {
        "label": "AI / Machine Learning",
        "anchor": "ai--machine-learning",
        "items": [
            {"name": "PyTorch", "slug": "pytorch", "color": "#EE4C2C", "url": "https://pytorch.org/docs/stable/index.html"},
            {"name": "TensorFlow", "slug": "tensorflow", "color": "#FF6F00", "url": "https://www.tensorflow.org/api_docs"},
            {"name": "Scikit-learn", "slug": "scikitlearn", "color": "#F7931E", "url": "https://scikit-learn.org/stable/"},
            {"name": "NumPy", "slug": "numpy", "color": "#4DABCF", "url": "https://numpy.org/doc/"},
            {"name": "Pandas", "slug": "pandas", "color": "#150458", "url": "https://pandas.pydata.org/docs/"},
        ],
    },
    "databases": {
        "label": "Databases & Storage",
        "anchor": "databases--storage",
        "items": [
            {"name": "PostgreSQL", "slug": "postgresql", "color": "#4169E1", "url": "https://www.postgresql.org/docs/"},
            {"name": "MongoDB", "slug": "mongodb", "color": "#47A248", "url": "https://www.mongodb.com/docs/"},
            {"name": "MySQL", "slug": "mysql", "color": "#4479A1", "url": "https://dev.mysql.com/doc/"},
            {"name": "Supabase", "slug": "supabase", "color": "#3FCF8E", "url": "https://supabase.com/docs"},
        ],
    },
    "tools": {
        "label": "Developer Tools & Infrastructure",
        "anchor": "developer-tools--infrastructure",
        "items": [
            {"name": "Git", "slug": "git", "color": "#F05032", "url": "https://git-scm.com/doc"},
            {"name": "GitHub", "slug": "github", "color": "#F8FAFC", "url": "https://docs.github.com/"},
            {"name": "Docker", "slug": "docker", "color": "#2496ED", "url": "https://docs.docker.com/"},
            {"name": "Linux", "slug": "linux", "color": "#FCC624", "url": "https://docs.kernel.org/"},
            {"name": "Postman", "slug": "postman", "color": "#FF6C37", "url": "https://learning.postman.com/docs/"},
        ],
    },
}
