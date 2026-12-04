from __future__ import annotations

from app.schemas import (
    FinancialRecord,
    HealthScore,
    HealthScoreBreakdown,
    RatioResult,
)


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    return max(lo, min(hi, v))


def _ratio(ratios: list[RatioResult], key: str) -> float | None:
    for r in ratios:
        if r.key == key:
            return r.value
    return None


def _latest(records: list[FinancialRecord]) -> FinancialRecord | None:
    return records[-1] if records else None


def _prior(records: list[FinancialRecord]) -> FinancialRecord | None:
    return records[-2] if len(records) >= 2 else None


def compute_health_score(records: list[FinancialRecord], ratios: list[RatioResult]) -> HealthScore:
    breakdown: list[HealthScoreBreakdown] = []
    latest = _latest(records)
    prior = _prior(records)

    # --- Winstgevendheid (30%) ---
    roe = _ratio(ratios, "roe")
    net_margin = _ratio(ratios, "net_margin")
    ebitda_margin = _ratio(ratios, "ebitda_margin")
    parts = [p for p in [roe, net_margin, ebitda_margin] if p is not None]
    if parts:
        avg = sum(parts) / len(parts)
        roe_score = _clamp(((roe or 0) / 0.20) * 100) if roe is not None else None
        margin_score = _clamp(((net_margin or 0) / 0.15) * 100) if net_margin is not None else None
        ebitda_score = _clamp(((ebitda_margin or 0) / 0.20) * 100) if ebitda_margin is not None else None
        sub = [s for s in [roe_score, margin_score, ebitda_score] if s is not None]
        prof_score = round(sum(sub) / len(sub), 1)
        prof_mot = f"ROE {roe or 'n/b'}, nettowinstmarge {net_margin or 'n/b'}, EBITDA-marge {ebitda_margin or 'n/b'}."
    else:
        prof_score, prof_mot = 0.0, "Onvoldoende gegevens voor rentabiliteitsanalyse."
    breakdown.append(HealthScoreBreakdown(key="winstgevendheid", label="Winstgevendheid",
                                           score=prof_score, weight=0.30, motivation=prof_mot))

    # --- Liquiditeit (20%) ---
    cr = _ratio(ratios, "current_ratio")
    qr = _ratio(ratios, "quick_ratio")
    liq_sub = [s for s in [
        _clamp((cr / 2.0) * 100) if cr is not None else None,
        _clamp((qr / 1.2) * 100) if qr is not None else None,
    ] if s is not None]
    liq_score = round(sum(liq_sub) / len(liq_sub), 1) if liq_sub else 0.0
    breakdown.append(HealthScoreBreakdown(key="liquiditeit", label="Liquiditeit",
        score=liq_score, weight=0.20,
        motivation=f"Current ratio {cr or 'n/b'}, quick ratio {qr or 'n/b'}."))

    # --- Solvabiliteit (25%) ---
    solv = _ratio(ratios, "solvability")
    debt = _ratio(ratios, "debt_ratio")
    sol_sub = [s for s in [
        _clamp((solv / 0.40) * 100) if solv is not None else None,
        _clamp(((1.0 - debt) / 0.6) * 100) if debt is not None else None,
    ] if s is not None]
    sol_score = round(sum(sol_sub) / len(sol_sub), 1) if sol_sub else 0.0
    breakdown.append(HealthScoreBreakdown(key="solvabiliteit", label="Solvabiliteit",
        score=sol_score, weight=0.25,
        motivation=f"Solvabiliteit {solv or 'n/b'}, debt ratio {debt or 'n/b'}."))

    # --- Groei (15%) ---
    if latest and prior and latest.revenue and prior.revenue:
        rev_growth = (latest.revenue - prior.revenue) / abs(prior.revenue)
        growth_parts = [_clamp(50 + rev_growth * 250)]
        if latest.net_income is not None and prior.net_income not in (None, 0):
            ni_growth = (latest.net_income - prior.net_income) / abs(prior.net_income)
            growth_parts.append(_clamp(50 + ni_growth * 150))
        growth_score = round(sum(growth_parts) / len(growth_parts), 1)
        growth_mot = f"Omzetgroei {rev_growth:+.1%} t.o.v. {prior.fiscal_year}."
    else:
        growth_score, growth_mot = 50.0, "Geen vergelijkingsjaar beschikbaar; neutrale score."
    breakdown.append(HealthScoreBreakdown(key="groei", label="Groei",
        score=growth_score, weight=0.15, motivation=growth_mot))

    # --- Kasstromen (10%) ---
    ocf = latest.operating_cash_flow if latest else None
    ni = latest.net_income if latest else None
    if ocf is not None:
        cf_score = 50.0
        if ocf > 0:
            cf_score += 25
        else:
            cf_score -= 50
        if ni is not None and ni != 0:
            cf_score += 25 if ocf >= ni else 0
        cf_score = _clamp(cf_score)
        cf_mot = f"Operationele kasstroom {ocf:,.0f}" + (f" vs. nettowinst {ni:,.0f}." if ni is not None else ".")
    else:
        cf_score, cf_mot = 50.0, "Geen kasstroomgegevens beschikbaar; neutrale score."
    breakdown.append(HealthScoreBreakdown(key="kasstromen", label="Kasstromen",
        score=cf_score, weight=0.10, motivation=cf_mot))

    total = round(sum(b.score * b.weight for b in breakdown), 1)
    return HealthScore(total=total, breakdown=breakdown)
