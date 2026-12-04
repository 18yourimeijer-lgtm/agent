from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


# ---------- Upload / document ----------
class DocumentOut(BaseModel):
    id: str
    filename: str
    file_size: int
    page_count: int | None = None
    status: Literal["queued", "processing", "done", "error"]
    progress: int
    stage: str | None = None
    error: str | None = None
    uploaded_at: str | None = None
    company_name: str | None = None
    health_score: float | None = None
    verdict: str | None = None


class UploadedResponse(BaseModel):
    documents: list[DocumentOut]


# ---------- Company profile ----------
class CompanyProfile(BaseModel):
    company_name: str | None = None
    sector: str | None = None
    main_activities: str | None = None
    employees: str | None = None
    countries: str | None = None
    strategy_mission: str | None = None


# ---------- Financiën ----------
class FinancialRecord(BaseModel):
    fiscal_year: str
    revenue: float | None = None                # omzet
    gross_profit: float | None = None           # brutowinst
    ebit: float | None = None
    ebitda: float | None = None
    net_income: float | None = None             # nettowinst
    total_assets: float | None = None
    equity: float | None = None                 # eigen vermogen
    total_liabilities: float | None = None      # vreemd vermogen (totaal)
    current_assets: float | None = None
    current_liabilities: float | None = None
    inventory: float | None = None
    cash: float | None = None
    operating_cash_flow: float | None = None
    capex: float | None = None
    currency: str | None = None
    source_note: str | None = None


class KpiItem(BaseModel):
    key: str
    label: str
    value: float | None
    unit: str = "EUR"
    fiscal_year: str | None = None


# ---------- Ratio's ----------
class RatioResult(BaseModel):
    key: str
    label: str
    category: Literal["liquiditeit", "solvabiliteit", "rentabiliteit"]
    value: float | None
    unit: str = "x"
    norm: str
    explanation: str
    traffic_light: Literal["green", "orange", "red", "unknown"]
    fiscal_year: str


# ---------- Trends ----------
class TrendPoint(BaseModel):
    fiscal_year: str
    revenue: float | None = None
    net_income: float | None = None
    equity: float | None = None
    total_liabilities: float | None = None
    operating_cash_flow: float | None = None
    free_cash_flow: float | None = None


class TrendMetric(BaseModel):
    key: str
    label: str
    direction: Literal["up", "down", "stable", "unknown"]
    change_pct: float | None = None
    interpretation: str | None = None


class TrendAnalysis(BaseModel):
    points: list[TrendPoint] = []
    metrics: list[TrendMetric] = []


# ---------- Strategie / risico / SWOT ----------
class StrategicAnalysis(BaseModel):
    key_developments: list[str] = []
    investments: list[str] = []
    growth_markets: list[str] = []
    key_products_services: list[str] = []
    management_challenges: list[str] = []
    ceo_statement_summary: str | None = None


class RiskItem(BaseModel):
    category: Literal[
        "Financieel risico",
        "Operationeel risico",
        "Markt- en concurrentierisico",
        "Juridisch risico",
        "ESG-risico",
        "Cybersecurity risico",
    ]
    description: str
    probability: Literal["Laag", "Middel", "Hoog"] | str
    impact: Literal["Laag", "Middel", "Hoog"] | str


class SwotAnalysis(BaseModel):
    strengths: list[str] = []
    weaknesses: list[str] = []
    opportunities: list[str] = []
    threats: list[str] = []


class HealthScoreBreakdown(BaseModel):
    key: str
    label: str
    score: float
    weight: float
    motivation: str


class HealthScore(BaseModel):
    total: float
    breakdown: list[HealthScoreBreakdown] = []


class ReportSection(BaseModel):
    heading: str
    content: str


class ControllerReport(BaseModel):
    summary: str
    sections: list[ReportSection] = []
    word_count: int | None = None


class InvestmentAnalysis(BaseModel):
    positive_signals: list[str] = []
    negative_signals: list[str] = []
    key_considerations: list[str] = []
    verdict: Literal["Zeer sterk", "Sterk", "Gemiddeld", "Zwak", "Zorgwekkend"]
    verdict_rationale: str


class CurrentEvents(BaseModel):
    title: str = "Wat speelt er momenteel binnen dit bedrijf?"
    key_events: list[str] = []
    organisational_changes: list[str] = []
    m_and_a: list[str] = []
    investment_projects: list[str] = []
    sustainability_initiatives: list[str] = []
    market_threats: list[str] = []
    expected_developments: list[str] = []
    management_summary: str = ""


# ---------- Samengevoegd resultaat ----------
class AnalysisResult(BaseModel):
    document_id: str
    filename: str
    profile: CompanyProfile
    financials: list[FinancialRecord] = []
    kpis: list[KpiItem] = []
    ratios: list[RatioResult] = []
    trends: TrendAnalysis = TrendAnalysis()
    strategic: StrategicAnalysis = Field(default_factory=StrategicAnalysis)
    risks: list[RiskItem] = []
    swot: SwotAnalysis = Field(default_factory=SwotAnalysis)
    health_score: HealthScore | None = None
    controller_report: ControllerReport | None = None
    investment: InvestmentAnalysis | None = None
    current_events: CurrentEvents | None = None
    generated_at: str | None = None
    model_used: str | None = None


class AnalysisOut(BaseModel):
    document: DocumentOut
    result: dict[str, Any]


class HealthCheck(BaseModel):
    status: str
    app: str
    version: str
    llm_configured: bool
    llm_model: str
