from __future__ import annotations

import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ExtractedPdf:
    text: str
    page_count: int
    per_page: list[str]


class PdfExtractionError(RuntimeError):
    pass


def extract_text(path: str) -> ExtractedPdf:
    """Extraheer tekst met pdfplumber, met PyPDF2 als fallback."""
    try:
        return _extract_with_pdfplumber(path)
    except Exception as exc:
        logger.warning("pdfplumber faalde (%s), fallback naar PyPDF2", exc)
        try:
            return _extract_with_pypdf2(path)
        except Exception as exc2:
            raise PdfExtractionError(f"PDF kon niet gelezen worden: {exc2}") from exc2


def _extract_with_pdfplumber(path: str) -> ExtractedPdf:
    import pdfplumber

    pages: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            pages.append(text)
    full = "\n\n".join(pages)
    if not full.strip():
        raise PdfExtractionError("Geen tekst gevonden (mogelijk een gescande PDF zonder tekstlaag).")
    return ExtractedPdf(text=full, page_count=len(pages), per_page=pages)


def _extract_with_pypdf2(path: str) -> ExtractedPdf:
    from PyPDF2 import PdfReader

    reader = PdfReader(path)
    pages = [(page.extract_text() or "") for page in reader.pages]
    full = "\n\n".join(pages)
    if not full.strip():
        raise PdfExtractionError("Geen tekst gevonden (mogelijk een gescande PDF zonder tekstlaag).")
    return ExtractedPdf(text=full, page_count=len(pages), per_page=pages)
