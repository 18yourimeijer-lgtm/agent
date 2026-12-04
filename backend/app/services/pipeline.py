from __future__ import annotations

import datetime as dt
import json
import logging

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.database import Analysis, AnalysisEvent, Document
from app.prompts import (
    BASE_SYSTEM,
    CONTROLLER_SYSTEM,
    CURRENT_EVENTS_SYSTEM,
    FINANCIALS_SYSTEM,
    INVESTMENT_SYSTEM,
    PROFILE_SYSTEM,
    RISKS_SYSTEM,
    STRATEGIC_SYSTEM,
    SWOT_SYSTEM,
)
from app.schemas import (
    AnalysisResult,
    CompanyProfile,
    ControllerReport,
    CurrentEvents,
    FinancialRecord,
    InvestmentAnalysis,
    ReportSection,
    RiskItem,
    StrategicAnalysis,
    SwotAnalysis,
)
from app.config import settings
from app.services import ratios as ratio_service
from app.services import trends as trend_service
from app.services.health_score import compute_health_score
from app.services.llm_client import LLMError, llm_client
from app.services.pdf_extraction import PdfExtractionError, extract_text

logger = logging.getLogger(__name__)


def _context(text: str, max_chars: int | None = None) -> str:
    limit = max_chars or settings.llm_context_chars
    if len(text) <= limit:
        return text
    head = text[: int(limit * 0.7)]
    tail = text[-int(limit * 0.3):]
    return f"{head}\n\n[... MIDDENDEEL INGEKORT ...]\n\n{tail}"


def _event(db: Session, document_id: str, stage: str, detail: str | None = None) -> None:
    db.add(AnalysisEvent(document_id=document_id, stage=stage, detail=detail))
    db.commit()


def _set_progress(db: Session, doc: Document, progress: int, stage: str) -> None:
    doc.progress = min(100, max(0, progress))
    doc.stage = stage
    doc.status = "processing"
    db.commit()


def _llm(system: str, instruction: str, text: str) -> dict:
    user = f"{instruction}\n\n=== JAARVERSLAG (fragment) ===\n{_context(text)}\n=== EINDE JAARVERSLAG ==="
    return llm_client.chat_json(system, user)


def run_analysis(document_id: str) -> None:
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        _run(db, document_id)
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def _run(db: Session, document_id: str) -> None:
    doc = db.get(Document, document_id)
    if doc is None:
        return
    try:
        _set_progress(db, doc, 5, "PDF wordt gelezen")
        extracted = extract_text(doc.stored_path)
        doc.page_count = extracted.page_count
        _event(db, doc.id, "pdf_extracted", f"{extracted.page_count} pagina's geextraheerd")
        _set_progress(db, doc, 15, "Tekst geextraheerd, AI-analyse gestart")

        text = extracted.text

        # 1. Bedrijfsprofiel
        profile_raw = _llm(PROFILE_SYSTEM, "Extraheer het bedrijfsprofiel.", text)
        profile = CompanyProfile(**{k: profile_raw.get(k) for k in CompanyProfile.model_fields})
        _set_progress(db, doc, 25, "Bedrijfsprofiel opgehaald")

        # 2. Financiële kerncijfers
        financial_raw = _llm(FINANCIALS_SYSTEM, "Extraheer alle financiële kerncijfers per boekjaar.", text)
        records = [FinancialRecord(**r) for r in financial_raw.get("records", [])]
        records.sort(key=lambda r: r.fiscal_year)
        _event(db, doc.id, "financials_extracted", f"{len(records)} boekjaren")
        _set_progress(db, doc, 40, f"Financiële cijfers opgehaald ({len(records)} boekjaren)")

        # 3. Deterministische berekeningen
        kpis = ratio_service.compute_kpis(records)
        ratio_results = [r.model_dump() for r in ratio_service.compute_ratios(records)]
        trends = trend_service.compute_trends(records).model_dump()
        _set_progress(db, doc, 50, "Ratio's en trends berekend")

        # 4. LLM-analyses (kunnen parallel, hier sequentieel met fouttolerantie)
        strategic = _safe_llm(
            lambda: StrategicAnalysis(**_llm(STRATEGIC_SYSTEM, "Analyseer de strategische paragrafen.", text)),
            StrategicAnalysis(), doc, db, "strategic")
        _set_progress(db, doc, 60, "Strategische analyse gereed")

        risks_raw = _safe_llm(
            lambda: _llm(RISKS_SYSTEM, "Identificeer en categoriseer alle risico's.", text),
            {"risks": []}, doc, db, "risks")
        risks = [RiskItem(**r) for r in risks_raw.get("risks", [])]
        _set_progress(db, doc, 70, f"{len(risks)} risico's geidentificeerd")

        swot = _safe_llm(
            lambda: SwotAnalysis(**_llm(SWOT_SYSTEM, "Genereer de SWOT-analyse.", text)),
            SwotAnalysis(), doc, db, "swot")

        controller = _safe_llm(
            lambda: _controller_from_raw(_llm(CONTROLLER_SYSTEM, "Schrijf het controller-rapport.", text)),
            None, doc, db, "controller_report")
        _set_progress(db, doc, 82, "Controller-rapport geschreven")

        investment = _safe_llm(
            lambda: InvestmentAnalysis(**_llm(INVESTMENT_SYSTEM, "Geef de investeringsanalyse met eindoordeel.", text)),
            None, doc, db, "investment")
        _set_progress(db, doc, 90, "Investeringsanalyse gereed")

        current_events = _safe_llm(
            lambda: CurrentEvents(**_llm(CURRENT_EVENTS_SYSTEM, "Maak de sectie 'Wat speelt er momenteel binnen dit bedrijf?'.", text)),
            None, doc, db, "current_events")

        # 5. Gezondheidsscore
        health = compute_health_score(records, ratio_service.compute_ratios(records))

        result = AnalysisResult(
            document_id=doc.id,
            filename=doc.filename,
            profile=profile,
            financials=records,
            kpis=kpis,
            ratios=ratio_results,
            trends=trends,
            strategic=strategic,
            risks=risks,
            swot=swot,
            health_score=health,
            controller_report=controller,
            investment=investment,
            current_events=current_events,
            generated_at=dt.datetime.utcnow().isoformat(),
            model_used=llm_client.model if llm_client.is_configured else None,
        )

        existing = db.query(Analysis).filter(Analysis.document_id == doc.id).first()
        if existing:
            existing.version += 1
            existing.result = result.model_dump()
            existing.company_name = profile.company_name
            existing.health_score = health.total
            existing.verdict = investment.verdict if investment else None
            existing.fiscal_years = [r.fiscal_year for r in records]
        else:
            db.add(Analysis(
                document_id=doc.id,
                result=result.model_dump(),
                company_name=profile.company_name,
                health_score=health.total,
                verdict=investment.verdict if investment else None,
                fiscal_years=[r.fiscal_year for r in records],
            ))

        doc.status = "done"
        doc.progress = 100
        doc.stage = "Analyse voltooid"
        doc.processed_at = dt.datetime.utcnow()
        doc.error = None
        db.commit()
    except (PdfExtractionError, LLMError) as exc:
        _fail(db, doc, str(exc))
    except Exception as exc:  # noqa: BLE001
        logger.exception("Onverwachte fout bij analyse van %s", doc.filename)
        _fail(db, doc, f"Onverwachte fout: {exc}")


def _controller_from_raw(raw: dict) -> ControllerReport:
    sections = [ReportSection(**s) for s in raw.get("sections", [])]
    body = " ".join([raw.get("summary", "")] + [s.get("content", "") for s in raw.get("sections", [])])
    word_count = raw.get("word_count") or len(body.split())
    return ControllerReport(summary=raw.get("summary", ""), sections=sections, word_count=word_count)


def _safe_llm(fn, fallback, doc: Document, db: Session, stage: str):
    """Voer een LLM-stap uit; bij falen wordt de stap overgeslagen met een event, de pipeline gaat door."""
    try:
        return fn()
    except (LLMError, ValidationError, KeyError, TypeError, AttributeError) as exc:
        logger.warning("LLM-stap '%s' faalde: %s", stage, exc)
        _event(db, doc.id, f"{stage}_failed", str(exc))
        return fallback


def _fail(db: Session, doc: Document, message: str) -> None:
    doc.status = "error"
    doc.stage = "Verwerking mislukt"
    doc.error = message
    db.add(AnalysisEvent(document_id=doc.id, stage="error", detail=message))
    db.commit()


def get_analysis_result(db: Session, document_id: str) -> dict | None:
    analysis = db.query(Analysis).filter(Analysis.document_id == document_id).first()
    return json.loads(json.dumps(analysis.result)) if analysis else None
