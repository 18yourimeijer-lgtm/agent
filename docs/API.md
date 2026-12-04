# API-documentatie — YearReport Analyst

Base URL (ontwikkeling): `http://localhost:8000/api` · Interactieve docs: `http://localhost:8000/docs`

## 1. Upload

```bash
curl -X POST http://localhost:8000/api/documents \
  -F "files=@jaarverslag2023.pdf" \
  -F "files=@jaarverslag2022.pdf"
```

Response `201`:

```json
{
  "documents": [
    {
      "id": "7bc56ce361604e32b3b3791868d6bc77",
      "filename": "jaarverslag2023.pdf",
      "file_size": 4821330,
      "page_count": null,
      "status": "queued",
      "progress": 0,
      "stage": "In wachtrij",
      "error": null,
      "uploaded_at": "2025-01-15T10:30:00",
      "company_name": null,
      "health_score": null,
      "verdict": null
    }
  ]
}
```

Foutcodes: `400` geen/geen geldige PDF · `413` groter dan `MAX_UPLOAD_MB` · `503` LLM niet geconfigureerd.

## 2. Verwerkingsstatus

```bash
curl http://localhost:8000/api/documents/{id}
```

`status`: `queued` → `processing` (met `progress` 0–100 en `stage`, bijv. *"Ratio's en trends berekend"*) → `done` of `error`. Poll dit endpoint (of `/api/documents`) tijdens verwerking.

## 3. Volledige analyse

```bash
curl http://localhost:8000/api/analyses/{id}
```

Response (verkort):

```json
{
  "document": { "id": "…", "status": "done", "company_name": "DemoCorp N.V.", "health_score": 80.6, "verdict": "Sterk" },
  "result": {
    "profile": { "company_name": "…", "sector": "…", "main_activities": "…", "employees": "…", "countries": "…", "strategy_mission": "…" },
    "financials": [ { "fiscal_year": "2022", "revenue": 500.0, "ebitda": 70.0, "equity": 180.0, "operating_cash_flow": 60.0 } ],
    "kpis": [ { "key": "revenue", "label": "Omzet", "value": 560.0, "unit": "EUR", "fiscal_year": "2023" } ],
    "ratios": [ { "key": "current_ratio", "label": "Current Ratio", "category": "liquiditeit", "value": 1.55, "unit": "x", "norm": "Gezond: 1.5x - 3.0x", "explanation": "…", "traffic_light": "green", "fiscal_year": "2023" } ],
    "trends": { "points": [ { "fiscal_year": "2022", "revenue": 500.0, "free_cash_flow": 35.0 } ], "metrics": [ { "key": "revenue", "label": "Omzet", "direction": "up", "change_pct": 0.12, "interpretation": "…" } ] },
    "strategic": { "key_developments": ["…"], "investments": ["…"], "growth_markets": ["…"], "key_products_services": ["…"], "management_challenges": ["…"], "ceo_statement_summary": "…" },
    "risks": [ { "category": "Financieel risico", "description": "…", "probability": "Middel", "impact": "Hoog" } ],
    "swot": { "strengths": ["…"], "weaknesses": ["…"], "opportunities": ["…"], "threats": ["…"] },
    "health_score": { "total": 80.6, "breakdown": [ { "key": "winstgevendheid", "label": "Winstgevendheid", "score": 85.0, "weight": 0.3, "motivation": "…" } ] },
    "controller_report": { "summary": "…", "sections": [ { "heading": "Financiële Positie", "content": "…" } ], "word_count": 812 },
    "investment": { "positive_signals": ["…"], "negative_signals": ["…"], "key_considerations": ["…"], "verdict": "Sterk", "verdict_rationale": "…" },
    "current_events": { "title": "Wat speelt er momenteel binnen dit bedrijf?", "key_events": ["…"], "m_and_a": ["…"], "management_summary": "…" },
    "generated_at": "2025-01-15T10:34:12",
    "model_used": "gpt-4o-mini"
  }
}
```

## 4. Export

```bash
curl -OJ http://localhost:8000/api/export/{id}/pdf    # PDF-rapport
curl -OJ http://localhost:8000/api/export/{id}/docx   # Word-rapport
curl -OJ http://localhost:8000/api/export/{id}/xlsx   # Excel ratio-overzicht (5 werkbladen)
```

`kind` ∈ `pdf` | `docx` | `xlsx`. De Excel-export bevat de werkbladen *Kerncijfers*, *Ratio's* (met verkeerslichtkleuren), *Trends*, *Risico's* en *SWOT & Score*.

## 5. Beheer

```bash
curl -X POST http://localhost:8000/api/documents/{id}/reprocess   # opnieuw analyseren
curl -X DELETE http://localhost:8000/api/documents/{id}           # verwijderen
curl http://localhost:8000/api/health                             # healthcheck
```

## 6. Foutafhandeling

Alle fouten volgen FastAPI-conventies:

```json
{ "detail": "'rapport.pdf' overschrijdt de limiet van 100 MB." }
```

Bij een mislukte verwerking blijft het document bestaan met `status: "error"` en een leesbare `error`-melding; herverwerking kan via `/reprocess`.
