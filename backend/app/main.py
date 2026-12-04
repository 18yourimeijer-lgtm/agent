from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import SessionLocal, init_db
from app.routes import analyses, documents
from app.routes import settings as settings_routes
from app.schemas import HealthCheck
from app.services.llm_client import llm_client

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "AI-gedreven analyse van jaarverslagen: bedrijfsprofiel, financiële kerncijfers, "
        "ratio-analyse, trends, risico's, SWOT, gezondheidsscore, controller-rapport en exports."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router, prefix="/api", tags=["documents"])
app.include_router(analyses.router, prefix="/api", tags=["analyses & export"])
app.include_router(settings_routes.router, prefix="/api", tags=["settings"])


@app.on_event("startup")
def on_startup() -> None:
    init_db()
    from app.routes.settings import _load_into_client

    with SessionLocal() as db:
        _load_into_client(db)


@app.get("/api/health", response_model=HealthCheck, tags=["system"])
def health():
    return HealthCheck(
        status="ok",
        app=settings.app_name,
        version=settings.app_version,
        llm_configured=llm_client.is_configured,
        llm_model=llm_client.effective_model,
    )


_STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

if _STATIC_DIR.is_dir():
    if (_STATIC_DIR / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=_STATIC_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa(full_path: str):
        candidate = _STATIC_DIR / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(_STATIC_DIR / "index.html")
