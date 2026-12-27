from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from auth.session import get_nav_profile, is_authenticated

router = APIRouter(tags=["roadmap"])

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parents[1]

templates = Jinja2Templates(directory=[str(BASE_DIR), str(ROOT_DIR / "templates")])

ROADMAP_TRACKS = {
    "ai_ml": {
        "title": "AI / ML Engineer",
        "duration": "16 Weeks",
        "gaps": ["PyTorch & Deep Learning", "Docker & Model Serving", "CI/CD Evaluation"],
        "phases": [
            {
                "phase": "Phase 1 · Foundations",
                "timeframe": "Weeks 1 - 4",
                "description": "Strengthen Python data tooling, probability, and SQL query fluency.",
                "tasks": [
                    {"label": "Master NumPy vectorization & Pandas pipelines", "done": True},
                    {"label": "Practice SQL window functions & CTEs", "done": True},
                    {"label": "Review linear algebra & probability essentials", "done": False},
                ],
            },
            {
                "phase": "Phase 2 · Core Machine Learning",
                "timeframe": "Weeks 5 - 9",
                "description": "Train, validate, and interpret classical supervised and unsupervised models.",
                "tasks": [
                    {"label": "Build regression & classification pipelines in Scikit-learn", "done": True},
                    {"label": "Compare cross-validation and hyperparameter tuning", "done": False},
                    {"label": "Ship an end-to-end tabular prediction notebook", "done": False},
                ],
            },
            {
                "phase": "Phase 3 · Deep Learning & NLP",
                "timeframe": "Weeks 10 - 13",
                "description": "Move into neural networks, embeddings, and practical LLM workflows.",
                "tasks": [
                    {"label": "Train a baseline classifier with PyTorch", "done": False},
                    {"label": "Build a small semantic search / RAG prototype", "done": False},
                ],
            },
            {
                "phase": "Phase 4 · Deployment & MLOps",
                "timeframe": "Weeks 14 - 16",
                "description": "Expose your models cleanly behind FastAPI services and containers.",
                "tasks": [
                    {"label": "Serve a model with FastAPI + Pydantic validation", "done": False},
                    {"label": "Containerize the inference API with Docker", "done": False},
                ],
            },
        ],
    },
    "backend": {
        "title": "Backend Engineer (Python)",
        "duration": "12 Weeks",
        "gaps": ["PostgreSQL Indexing", "Caching (Redis)", "Automated Testing"],
        "phases": [
            {
                "phase": "Phase 1 · API Fundamentals",
                "timeframe": "Weeks 1 - 3",
                "description": "Design clean REST contracts, status codes, and FastAPI routers.",
                "tasks": [
                    {"label": "Organize modular FastAPI routers & schemas", "done": True},
                    {"label": "Implement request validation & error handling", "done": True},
                ],
            },
            {
                "phase": "Phase 2 · Databases & ORM",
                "timeframe": "Weeks 4 - 7",
                "description": "Model relational schemas, migrations, and query performance.",
                "tasks": [
                    {"label": "Design normalized SQL tables with foreign keys", "done": True},
                    {"label": "Add migrations and inspect query execution plans", "done": False},
                ],
            },
            {
                "phase": "Phase 3 · Auth, Testing & Ops",
                "timeframe": "Weeks 8 - 12",
                "description": "Secure APIs and automate verification before deployment.",
                "tasks": [
                    {"label": "Wire JWT / session authentication & RBAC", "done": False},
                    {"label": "Write pytest API integration tests", "done": False},
                    {"label": "Dockerize app with health check endpoint", "done": False},
                ],
            },
        ],
    },
    "fullstack": {
        "title": "Full-Stack Developer",
        "duration": "14 Weeks",
        "gaps": ["TypeScript", "Component Architecture", "End-to-End Testing"],
        "phases": [
            {
                "phase": "Phase 1 · Modern Frontend",
                "timeframe": "Weeks 1 - 5",
                "description": "Master semantic HTML, responsive CSS Grid, and accessible UI states.",
                "tasks": [
                    {"label": "Build responsive multi-page layouts with CSS variables", "done": True},
                    {"label": "Master fetch(), async/await, and DOM state updates", "done": True},
                ],
            },
            {
                "phase": "Phase 2 · API Integration",
                "timeframe": "Weeks 6 - 10",
                "description": "Connect interactive frontends cleanly to FastAPI backends.",
                "tasks": [
                    {"label": "Build CRUD forms with inline validation feedback", "done": False},
                    {"label": "Handle loading, empty, and error UI states gracefully", "done": False},
                ],
            },
            {
                "phase": "Phase 3 · Quality & Launch",
                "timeframe": "Weeks 11 - 14",
                "description": "Polish performance, security basics, and deployment automation.",
                "tasks": [
                    {"label": "Add light/dark theme persistence and keyboard nav", "done": True},
                    {"label": "Deploy full-stack capstone project with CI checks", "done": False},
                ],
            },
        ],
    },
}


@router.get("/roadmap")
def roadmap_page(request: Request):
    authed = is_authenticated(request)
    return templates.TemplateResponse(
        request=request,
        name="roadmap.html",
        context={
            "active_page": "roadmap",
            "tracks": ROADMAP_TRACKS,
            "auth_required": not authed,
            "nav_profile": get_nav_profile(request) if authed else None,
        },
    )
