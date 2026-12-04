from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routes import analyses, documents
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


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/api/health", response_model=HealthCheck, tags=["system"])
def health():
    return HealthCheck(
        status="ok",
        app=settings.app_name,
        version=settings.app_version,
        llm_configured=llm_client.is_configured,
        llm_model=llm_client.model,
    )
