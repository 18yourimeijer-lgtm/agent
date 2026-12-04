from __future__ import annotations

from app.schemas import FinancialRecord, TrendAnalysis, TrendMetric, TrendPoint
from app.services.ratios import compute_free_cash_flow


def _fmt_pct(v: float) -> str:
    return f"{v:+.1%}"


def compute_trends(records: list[FinancialRecord]) -> TrendAnalysis:
    points = [
        TrendPoint(
            fiscal_year=r.fiscal_year,
            revenue=r.revenue,
            net_income=r.net_income,
            equity=r.equity,
            total_liabilities=r.total_liabilities,
            operating_cash_flow=r.operating_cash_flow,
            free_cash_flow=compute_free_cash_flow(r),
        )
        for r in records
    ]
    metrics: list[TrendMetric] = []

    def pct(cur: float | None, prev: float | None) -> float | None:
        if cur is None or prev in (None, 0):
            return None
        return round((cur - prev) / abs(prev), 4)

    def add(key: str, label: str, getter, higher_is_better: bool = True):
        if len(records) < 2:
            return
        cur = getter(records[-1])
        prev = getter(records[-2])
        change = pct(cur, prev)
        if change is None:
            direction, interp = "unknown", "Onvoldoende gegevens voor vergelijking."
        else:
            if abs(change) < 0.02:
                direction = "stable"
            elif (change > 0) == higher_is_better:
                direction = "up"
            else:
                direction = "down"
            interp = f"{label}: {_fmt_pct(change)} in {records[-1].fiscal_year} t.o.v. {records[-2].fiscal_year}."
        metrics.append(TrendMetric(key=key, label=label, direction=direction,
                                   change_pct=change, interpretation=interp))

    add("revenue", "Omzet", lambda r: r.revenue)
    add("net_income", "Nettowinst", lambda r: r.net_income)
    add("equity", "Eigen vermogen", lambda r: r.equity)
    add("total_liabilities", "Vreemd vermogen (schulden)", lambda r: r.total_liabilities, higher_is_better=False)
    add("operating_cash_flow", "Operationele kasstroom", lambda r: r.operating_cash_flow)
    add("free_cash_flow", "Vrije kasstroom", lambda r: compute_free_cash_flow(r))

    return TrendAnalysis(points=points, metrics=metrics)
