from __future__ import annotations

from app.schemas import FinancialRecord, RatioResult

TRAFFIC_LIGHT = str


def _tl(value: float, green_low: float, orange_low: float, higher_is_better: bool = True) -> TRAFFIC_LIGHT:
    if higher_is_better:
        if value >= green_low:
            return "green"
        if value >= orange_low:
            return "orange"
        return "red"
    if value <= green_low:
        return "green"
    if value <= orange_low:
        return "orange"
    return "red"


def _safe(num: float | None, den: float | None) -> float | None:
    if num is None or den in (None, 0):
        return None
    return round(num / den, 4)


def compute_ratios(records: list[FinancialRecord]) -> list[RatioResult]:
    results: list[RatioResult] = []
    for rec in records:
        y = rec.fiscal_year
        cr = _safe(rec.current_assets, rec.current_liabilities)
        qr = _safe(
            (rec.current_assets - rec.inventory) if rec.current_assets is not None else None,
            rec.current_liabilities,
        )
        solv = _safe(rec.equity, rec.total_assets)
        debt_ratio = _safe(rec.total_liabilities, rec.total_assets)
        roa = _safe(rec.net_income, rec.total_assets)
        roe = _safe(rec.net_income, rec.equity)
        net_margin = _safe(rec.net_income, rec.revenue)
        ebitda_margin = _safe(rec.ebitda, rec.revenue)

        def add(key, label, category, value, unit, norm, explanation, light):
            results.append(RatioResult(
                key=key, label=label, category=category, value=value, unit=unit,
                norm=norm, explanation=explanation,
                traffic_light=light if value is not None else "unknown",
                fiscal_year=y,
            ))

        add("current_ratio", "Current Ratio", "liquiditeit", cr, "x",
            "Gezond: 1.5x - 3.0x", 
            "Kortlopende activa gedeeld door kortlopende schulden. Meet het vermogen om aan kortlopende verplichtingen te voldoen.",
            _tl(cr, 1.5, 1.0) if cr is not None else "unknown")
        add("quick_ratio", "Quick Ratio", "liquiditeit", qr, "x",
            "Gezond: >= 1.0x",
            "Zoals de current ratio, maar zonder voorraad. Strafferere maatstaf voor directe liquiditeit.",
            _tl(qr, 1.0, 0.7) if qr is not None else "unknown")
        add("solvability", "Solvabiliteitspercentage", "solvabiliteit", solv, "%",
            "Gezond: >= 25% | Zwak: < 15%",
            "Eigen vermogen als deel van het totaal vermogen. Geeft weer hoeveel verlies het bedrijf kan opvangen.",
            _tl(solv, 0.25, 0.15) if solv is not None else "unknown")
        add("debt_ratio", "Debt Ratio", "solvabiliteit", debt_ratio, "%",
            "Gezond: <= 50% | Risicovol: > 70%",
            "Vreemd vermogen als deel van het totaal vermogen. Hoe hoger, hoe afhankelijker van schuldeisers.",
            _tl(debt_ratio, 0.5, 0.7, higher_is_better=False) if debt_ratio is not None else "unknown")
        add("roa", "ROA", "rentabiliteit", roa, "%",
            "Gezond: >= 5%",
            "Return on Assets: nettowinst gedeeld door totaal activa. Efficiëntie van vermogensaanwending.",
            _tl(roa, 0.05, 0.02) if roa is not None else "unknown")
        add("roe", "ROE", "rentabiliteit", roe, "%",
            "Gezond: >= 10%",
            "Return on Equity: rendement voor de aandeelhouders op het eigen vermogen.",
            _tl(roe, 0.10, 0.05) if roe is not None else "unknown")
        add("net_margin", "Nettowinstmarge", "rentabiliteit", net_margin, "%",
            "Gezond: >= 8%",
            "Nettowinst als percentage van de omzet. Wat er van elke geïncasseerde euro overblijft.",
            _tl(net_margin, 0.08, 0.03) if net_margin is not None else "unknown")
        add("ebitda_margin", "EBITDA-marge", "rentabiliteit", ebitda_margin, "%",
            "Gezond: >= 12%",
            "Operationele cashgenererende kracht vóór afschrijvingen, rente en belastingen.",
            _tl(ebitda_margin, 0.12, 0.06) if ebitda_margin is not None else "unknown")

    return results


def compute_kpis(records: list[FinancialRecord]) -> list[dict]:
    if not records:
        return []
    latest = records[-1]
    free_cash_flow = None
    if latest.operating_cash_flow is not None and latest.capex is not None:
        free_cash_flow = round(latest.operating_cash_flow - latest.capex, 2)
    elif latest.operating_cash_flow is not None:
        free_cash_flow = latest.operating_cash_flow

    items = [
        ("revenue", "Omzet", latest.revenue),
        ("gross_profit", "Brutowinst", latest.gross_profit),
        ("ebit", "EBIT", latest.ebit),
        ("ebitda", "EBITDA", latest.ebitda),
        ("net_income", "Nettowinst", latest.net_income),
        ("total_assets", "Totaal activa", latest.total_assets),
        ("equity", "Eigen vermogen", latest.equity),
        ("total_liabilities", "Vreemd vermogen", latest.total_liabilities),
        ("operating_cash_flow", "Operationele kasstroom", latest.operating_cash_flow),
        ("free_cash_flow", "Vrije kasstroom", free_cash_flow),
    ]
    return [
        {"key": k, "label": lbl, "value": v, "unit": latest.currency or "EUR", "fiscal_year": latest.fiscal_year}
        for k, lbl, v in items
    ]


def compute_free_cash_flow(rec: FinancialRecord) -> float | None:
    if rec.operating_cash_flow is None:
        return None
    if rec.capex is not None:
        return round(rec.operating_cash_flow - rec.capex, 2)
    return rec.operating_cash_flow
