from __future__ import annotations

import datetime as dt
import uuid

from sqlalchemy import JSON, Column, DateTime, Float, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def _uuid() -> str:
    return uuid.uuid4().hex


class Document(Base):
    __tablename__ = "documents"

    id = Column(String(32), primary_key=True, default=_uuid)
    filename = Column(String(512), nullable=False)
    stored_path = Column(String(1024), nullable=False)
    file_size = Column(Integer, nullable=False, default=0)
    page_count = Column(Integer, nullable=True)
    status = Column(String(32), nullable=False, default="queued")  # queued|processing|done|error
    progress = Column(Integer, nullable=False, default=0)          # 0-100
    stage = Column(String(128), nullable=True)                     # huidige verwerkingsstap
    error = Column(Text, nullable=True)
    uploaded_at = Column(DateTime, default=dt.datetime.utcnow)
    processed_at = Column(DateTime, nullable=True)


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(String(32), primary_key=True, default=_uuid)
    document_id = Column(String(32), nullable=False, index=True)
    version = Column(Integer, nullable=False, default=1)

    company_name = Column(String(256), nullable=True)
    fiscal_years = Column(JSON, nullable=True)      # ["2022", "2023", ...]
    health_score = Column(Float, nullable=True)     # 0-100
    verdict = Column(String(32), nullable=True)     # Zeer sterk ... Zorgwekkend

    result = Column(JSON, nullable=False)           # volledige analyse (AnalysisResult)
    created_at = Column(DateTime, default=dt.datetime.utcnow)


class AnalysisEvent(Base):
    __tablename__ = "analysis_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(String(32), nullable=False, index=True)
    stage = Column(String(128), nullable=False)
    detail = Column(Text, nullable=True)
    created_at = Column(DateTime, default=dt.datetime.utcnow)


class AppSetting(Base):
    __tablename__ = "app_settings"

    key = Column(String(64), primary_key=True)
    value = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=dt.datetime.utcnow, onupdate=dt.datetime.utcnow)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
