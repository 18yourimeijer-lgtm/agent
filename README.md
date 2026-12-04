# YearReport Analyst

AI-gedreven analyse van jaarverslagen. Upload een jaarverslag (PDF) en de applicatie genereert automatisch een professionele **Finance & Control analyse** — alsof deze door een financial controller of bedrijfsanalist is geschreven.

![Stack](https://img.shields.io/badge/stack-React%20%2B%20Tailwind%20%7C%20FastAPI%20%7C%20pdfplumber%20%7C%20LLM-teal)

## Functionaliteiten

| # | Functionaliteit | Waar |
|---|----------------|------|
| 1 | **PDF-upload** (multi, tot 100 MB, live verwerkingsstatus) | Uploadpaneel in de zijbalk |
| 2 | **Bedrijfsprofiel** (naam, sector, activiteiten, medewerkers, landen, strategie) | Tab *Overzicht* |
| 3 | **Financiële analyse** — omzet, brutowinst, EBIT, EBITDA, nettowinst, activa, eigen/vreemd vermogen, kasstromen als KPI-cards | Tab *Overzicht* |
| 4 | **Ratio-analyse** — Current/Quick Ratio, solvabiliteit, debt ratio, ROA, ROE, marges — met normwaarden, uitleg en verkeerslichtindicator | Tab *Ratio's & Trends* |
| 5 | **Trendanalyse** per boekjaar met interactieve grafieken (Recharts) | Tab *Overzicht* en *Ratio's & Trends* |
| 6 | **Strategische analyse** (CEO-statement, investeringen, groeimarkten, uitdagingen) | Tab *Strategie & Risico's* |
| 7 | **Risicoanalyse** — 6 categorieën, kans × impact | Tab *Strategie & Risico's* |
| 8 | **SWOT-analyse** | Tab *SWOT & Score* |
| 9 | **Financiële gezondheidsscore** 0–100 als dashboardmeter, met breakdown per factor | Tab *SWOT & Score* |
| 10 | **Controller-oordeel** — ±800 woorden in HBO F&C-stijl | Tab *Controller-rapport* |
| 11 | **Investeringsanalyse** met eindbeoordeling (Zeer sterk → Zorgwekkend) | Tab *Overzicht* |
| 12 | **Export** naar PDF, Word en Excel | Knoppen in de dashboardheader |
| ➕ | **"Wat speelt er momenteel binnen dit bedrijf?"** — managementsamenvatting (max. 1 A4) | Tab *Wat speelt er?* |

Ratio-berekeningen en de gezondheidsscore worden **deterministisch in Python** berekend (niet door het LLM), zodat cijfers reproduceerbaar en controleerbaar zijn. Het LLM wordt gebruikt voor extractie van tekst en narratieve analyses.

## Architectuur

```
yearreport-analyst/
├── backend/                  # FastAPI (Python 3.12)
│   ├── app/
│   │   ├── main.py           # API-entrypoint, CORS, routers
│   │   ├── config.py         # Instelbare configuratie (pydantic-settings)
│   │   ├── database.py       # SQLAlchemy-modellen + SQLite (of andere via DATABASE_URL)
│   │   ├── schemas.py        # Pydantic-datacontracten (AnalysisResult)
│   │   ├── prompts/          # Alle LLM-prompts (Nederlands, JSON-output)
│   │   ├── routes/
│   │   │   ├── documents.py  # Upload, status, herverwerking, verwijderen
│   │   │   └── analyses.py   # Analyse ophalen + exports
│   │   └── services/
│   │       ├── pdf_extraction.py   # pdfplumber (fallback PyPDF2)
│   │       ├── llm_client.py       # OpenAI-compatibele client (instelbare provider)
│   │       ├── pipeline.py         # Orkestratie van de volledige analyse
│   │       ├── ratios.py           # KPI's + ratio's + verkeerslichten
│   │       ├── trends.py           # Trendanalyse per boekjaar
│   │       ├── health_score.py     # Score 0–100 met weging
│   │       └── export_service.py   # PDF (reportlab), Word (python-docx), Excel (openpyxl)
│   └── requirements.txt
├── frontend/                 # React 18 + Vite + Tailwind CSS + Recharts
│   └── src/
│       ├── components/       # KPI-cards, ratio-tabellen, grafieken, gauge, SWOT, ...
│       ├── pages/Dashboard.jsx
│       ├── hooks/useData.js  # Polling + analyse-fetching
│       └── api/client.js
└── docker-compose.yml
```

### Verwerkingspipeline

1. Upload → bestand opgeslagen, status `queued`
2. **pdfplumber** extraheert tekst per pagina (fallback: PyPDF2)
3. LLM-extractie: bedrijfsprofiel en financiële kerncijfers per boekjaar (JSON)
4. Deterministische berekening: KPI's, ratio's, trends, gezondheidsscore
5. LLM-analyses: strategie, risico's, SWOT, controller-rapport, investeringsoordeel, "Wat speelt er?"
6. Resultaat opgeslagen in `analyses` (versiebeheer bij herverwerking); status `done` met voortgang per stap

Per LLM-stap wordt de voortgang in de database bijgewerkt (`stage` + `progress`); het dashboard pollt elke 2,5 s en toont de live status. Faalt één LLM-stap, dan gaat de rest van de pipeline door (fail-soft per sectie).

## Snel starten (ontwikkeling)

### 1. Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                 # vul LLM_API_KEY in
uvicorn app.main:app --reload --port 8000
```

De interactieve API-documentatie staat op <http://localhost:8000/docs>.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173 (proxy naar backend op :8000)
```

### 3. Of met Docker

```bash
cp backend/.env.example backend/.env   # vul LLM_API_KEY in
docker compose up --build              # frontend op http://localhost:8080
```

## LLM-provider instellen

Elke OpenAI-compatibele provider werkt (OpenAI, Azure OpenAI, Mistral, OpenRouter, Ollama, vLLM, …):

```env
LLM_API_BASE_URL=https://api.openai.com/v1   # bijv. https://api.mistral.ai/v1 of http://localhost:11434/v1
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini                        # bijv. mistral-large-latest, llama3.1
LLM_TEMPERATURE=0.2
LLM_MAX_TOKENS=4096
LLM_CONTEXT_CHARS=60000                      # hoeveelheid PDF-tekst per LLM-call
```

Alle prompts staan centraal in `backend/app/prompts/__init__.py` en kunnen daar aangepast worden zonder code te wijzigen.

## Configuratie (backend/.env)

| Variabele | Standaard | Betekenis |
|-----------|-----------|-----------|
| `LLM_API_BASE_URL` | `https://api.openai.com/v1` | Endpoint van de LLM-provider |
| `LLM_API_KEY` | — | API-sleutel (verplicht) |
| `LLM_MODEL` | `gpt-4o-mini` | Modelnaam |
| `LLM_TEMPERATURE` | `0.2` | Lagere temperatuur = factueler |
| `LLM_MAX_TOKENS` | `4096` | Maximale responslengte per call |
| `LLM_CONTEXT_CHARS` | `60000` | Hoeveelheid documenttekst per call |
| `MAX_UPLOAD_MB` | `100` | Uploadlimiet per PDF |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Toegestane frontend-origins |
| `DATABASE_URL` | `sqlite:///./yearreport.db` | Elke SQLAlchemy-URL (bijv. PostgreSQL) |
| `UPLOAD_DIR` | `./uploads` | Opslaglocatie geüploade PDF's |

## Database-structuur

| Tabel | Kolommen | Doel |
|-------|----------|------|
| `documents` | `id` (PK), `filename`, `stored_path`, `file_size`, `page_count`, `status` (`queued\|processing\|done\|error`), `progress` (0–100), `stage`, `error`, `uploaded_at`, `processed_at` | Geüploade jaarverslagen + verwerkingsstatus |
| `analyses` | `id` (PK), `document_id` (FK/index), `version`, `company_name`, `fiscal_years` (JSON), `health_score`, `verdict`, `result` (JSON, volledige `AnalysisResult`), `created_at` | Gegenereerde analyses, versiebeheer bij herverwerking |
| `analysis_events` | `id` (PK), `document_id` (index), `stage`, `detail`, `created_at` | Auditlog van de pipeline (stappen, fouten) |

## API-routes

Zie [docs/API.md](docs/API.md) voor voorbeelden. Samengevat:

| Methode | Endpoint | Doel |
|---------|----------|------|
| `POST` | `/api/documents` | Upload één of meer PDF's (multipart `files`) |
| `GET` | `/api/documents` | Lijst met status/voortgang |
| `GET` | `/api/documents/{id}` | Status van één document |
| `DELETE` | `/api/documents/{id}` | Verwijderen (bestand + analyse) |
| `POST` | `/api/documents/{id}/reprocess` | Opnieuw analyseren |
| `GET` | `/api/analyses/{id}` | Volledige `AnalysisResult` (JSON) |
| `GET` | `/api/export/{id}/pdf\|docx\|xlsx` | Export als PDF-rapport, Word-rapport of Excel ratio-overzicht |
| `GET` | `/api/health` | Healthcheck + LLM-configuratiestatus |

## Gezondheidsscore (0–100)

Gewogen som van vijf factoren:

| Factor | Gewicht | Toelichting |
|--------|---------|-------------|
| Winstgevendheid | 30% | ROE, nettowinstmarge, EBITDA-marge ten opzichte van benchmarks (20% / 15% / 20%) |
| Liquiditeit | 20% | Current ratio (t.o.v. 2,0) en quick ratio (t.o.v. 1,2) |
| Solvabiliteit | 25% | Solvabiliteit (t.o.v. 40%) en debt ratio (t.o.v. 40% schuld) |
| Groei | 15% | Omzet- en winstgroei t.o.v. vorig boekjaar |
| Kasstromen | 10% | Positieve operationele kasstroom, kasstroom vs. nettowinst |

Zonder vergelijkingsjaar krijgt groei een neutrale score van 50.

## Aandachtspunten

- Vereist **tekstgebaseerde** PDF's; gescande documenten zonder tekstlaag worden geweigerd (OCR is niet inbegrepen).
- AI-output kan fouten bevatten — controleer geëxtraheerde kerncijfers altijd tegen de originele jaarrekening (disclaimer staat ook in elke export).
- Bij grote jaarverslagen (> 200 pagina's) duren LLM-stappen enkele minuten; de voortgang is live zichtbaar.
- De background-processing gebruikt FastAPI `BackgroundTasks`; voor zware productielasten kan de pipeline eenvoudig naar een worker (bijv. Celery/RQ) worden verplaatst.
