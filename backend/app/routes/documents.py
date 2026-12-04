from __future__ import annotations

import os
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.database import Analysis, Document, get_db
from app.schemas import DocumentOut, UploadedResponse
from app.services.llm_client import llm_client
from app.services.pipeline import run_analysis

router = APIRouter()

ALLOWED_EXTENSIONS = {".pdf"}


def _to_out(db: Session, doc: Document) -> DocumentOut:
    analysis = db.query(Analysis).filter(Analysis.document_id == doc.id).first()
    return DocumentOut(
        id=doc.id,
        filename=doc.filename,
        file_size=doc.file_size,
        page_count=doc.page_count,
        status=doc.status,
        progress=doc.progress,
        stage=doc.stage,
        error=doc.error,
        uploaded_at=doc.uploaded_at.isoformat() if doc.uploaded_at else None,
        company_name=analysis.company_name if analysis else None,
        health_score=analysis.health_score if analysis else None,
        verdict=analysis.verdict if analysis else None,
    )


def _get_document_or_404(db: Session, document_id: str) -> Document:
    doc = db.get(Document, document_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Document niet gevonden.")
    return doc


@router.post("/documents", response_model=UploadedResponse)
async def upload_documents(
    background_tasks: BackgroundTasks,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    """Upload één of meerdere jaarverslagen (PDF)."""
    if not files:
        raise HTTPException(status_code=400, detail="Geen bestanden ontvangen.")
    if not llm_client.is_configured:
        raise HTTPException(
            status_code=503,
            detail="LLM is niet geconfigureerd. Vul een API-sleutel in via het tandwiel (instellingen) in de app.",
        )

    os.makedirs(settings.upload_dir, exist_ok=True)
    created: list[Document] = []

    for file in files:
        filename = file.filename or "jaarverslag.pdf"
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail=f"'{filename}' is geen PDF-bestand.")

        content = await file.read()
        if len(content) > settings.max_upload_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"'{filename}' overschrijdt de limiet van {settings.max_upload_mb} MB.",
            )
        if not content:
            raise HTTPException(status_code=400, detail=f"'{filename}' is leeg.")

        document_id = uuid.uuid4().hex
        stored_path = os.path.join(settings.upload_dir, f"{document_id}.pdf")
        with open(stored_path, "wb") as f:
            f.write(content)

        doc = Document(
            id=document_id,
            filename=filename,
            stored_path=stored_path,
            file_size=len(content),
            status="queued",
            stage="In wachtrij",
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)
        created.append(doc)

    for doc in created:
        background_tasks.add_task(run_analysis, doc.id)

    return UploadedResponse(documents=[_to_out(db, d) for d in created])


@router.get("/documents", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    docs = db.query(Document).order_by(Document.uploaded_at.desc()).all()
    return [_to_out(db, d) for d in docs]


@router.get("/documents/{document_id}", response_model=DocumentOut)
def get_document(document_id: str, db: Session = Depends(get_db)):
    return _to_out(db, _get_document_or_404(db, document_id))


@router.delete("/documents/{document_id}")
def delete_document(document_id: str, db: Session = Depends(get_db)):
    doc = _get_document_or_404(db, document_id)
    try:
        if os.path.exists(doc.stored_path):
            os.remove(doc.stored_path)
    except OSError:
        pass
    db.query(Analysis).filter(Analysis.document_id == document_id).delete()
    db.delete(doc)
    db.commit()
    return {"detail": "Document verwijderd."}


@router.post("/documents/{document_id}/reprocess", response_model=DocumentOut)
def reprocess_document(document_id: str, background_tasks: BackgroundTasks,
                       db: Session = Depends(get_db)):
    doc = _get_document_or_404(db, document_id)
    if not llm_client.is_configured:
        raise HTTPException(status_code=503, detail="LLM is niet geconfigureerd. Vul eerst een API-sleutel in via het tandwiel (instellingen).")
    doc.status = "queued"
    doc.progress = 0
    doc.stage = "In wachtrij"
    doc.error = None
    db.commit()
    background_tasks.add_task(run_analysis, doc.id)
    return _to_out(db, doc)
