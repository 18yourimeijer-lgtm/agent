from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import AnalysisOut, DocumentOut
from app.services.export_service import export_docx, export_pdf, export_xlsx
from app.services.pipeline import get_analysis_result
from app.routes.documents import _get_document_or_404, _to_out

router = APIRouter()

EXPORTERS = {
    "pdf": ("application/pdf", "pdf", export_pdf),
    "docx": ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", "docx", export_docx),
    "xlsx": ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "xlsx", export_xlsx),
}


def _load_analysis_or_404(db: Session, document_id: str) -> dict:
    result = get_analysis_result(db, document_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Analyse niet gevonden of nog niet gereed.")
    return result


@router.get("/analyses/{document_id}", response_model=AnalysisOut)
def get_analysis(document_id: str, db: Session = Depends(get_db)):
    doc = _get_document_or_404(db, document_id)
    result = _load_analysis_or_404(db, document_id)
    return AnalysisOut(document=DocumentOut(**_to_out(db, doc).model_dump()), result=result)


@router.get("/export/{document_id}/{kind}")
def export_report(document_id: str, kind: str, db: Session = Depends(get_db)):
    if kind not in EXPORTERS:
        raise HTTPException(status_code=400, detail="Kies 'pdf', 'docx' of 'xlsx'.")
    result = _load_analysis_or_404(db, document_id)
    doc = _get_document_or_404(db, document_id)

    media_type, ext, exporter = EXPORTERS[kind]
    content = exporter(result)
    safe_name = (result.get("profile", {}).get("company_name") or doc.filename or "jaarverslag")
    for ch in '<>:"/\\|?*':
        safe_name = safe_name.replace(ch, "_")
    filename = f"YearReport_Analysis_{safe_name}.{ext}"

    return StreamingResponse(
        iter([content]),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
