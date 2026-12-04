from __future__ import annotations

import io
from datetime import datetime

from app.schemas import AnalysisResult


def _money(v: float | None, currency: str = "EUR") -> str:
    if v is None:
        return "n/b"
    suffix = ""
    abs_v = abs(v)
    if abs_v >= 1_000_000_000:
        suffix, val = " mld", v / 1_000_000_000
    elif abs_v >= 1_000_000:
        suffix, val = " mln", v / 1_000_000
    elif abs_v >= 1_000:
        suffix, val = " k", v / 1_000
    else:
        val = v
    return f"{currency} {val:,.1f}{suffix}".replace(",", "X").replace(".", ",").replace("X", ".")


def _pct(v: float | None) -> str:
    return "n/b" if v is None else f"{v:.1%}".replace(".", ",")


def _x(v: float | None) -> str:
    return "n/b" if v is None else f"{v:.2f}x".replace(".", ",")


def _ensure_model(result: AnalysisResult | dict) -> AnalysisResult:
    if isinstance(result, AnalysisResult):
        return result
    return AnalysisResult(**result)


# ---------------------------------------------------------------- PDF (reportlab)

def export_pdf(result: AnalysisResult | dict) -> bytes:
    result = _ensure_model(result)
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
    )

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=20, textColor=colors.HexColor("#0f766e"), spaceAfter=6)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=14, textColor=colors.HexColor("#134e4a"), spaceBefore=14, spaceAfter=4)
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=9.5, leading=13.5)
    small = ParagraphStyle("Small", parent=styles["BodyText"], fontSize=8, textColor=colors.HexColor("#555555"))

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                            leftMargin=2 * cm, rightMargin=2 * cm, title="YearReport Analyst")
    story: list = []
    profile = result.profile

    story.append(Paragraph("YearReport Analyst", h1))
    story.append(Paragraph(
        f"<b>{profile.company_name or result.filename}</b> — Finance &amp; Control analyse · "
        f"{profile.sector or 'sector n/b'} · Gegenereerd op {datetime.utcnow().strftime('%d-%m-%Y %H:%M')}",
        small))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#0f766e")))
    story.append(Spacer(1, 8))

    if result.health_score:
        story.append(Paragraph(f"Financiële Gezondheidsscore: <b>{result.health_score.total:.0f}/100</b>", h2))
        for b in result.health_score.breakdown:
            story.append(Paragraph(f"• <b>{b.label}</b> ({b.weight:.0%}): {b.score:.0f}/100 — {b.motivation}", body))

    if result.controller_report:
        story.append(Paragraph("Controller Oordeel", h2))
        story.append(Paragraph(result.controller_report.summary.replace("\n", "<br/>"), body))
        for s in result.controller_report.sections:
            story.append(Paragraph(s.heading, ParagraphStyle("H3", parent=h2, fontSize=11)))
            story.append(Paragraph(s.content.replace("\n", "<br/>"), body))

    if result.kpis:
        story.append(Paragraph("Kerncijfers (laatste boekjaar)", h2))
        rows = [["Indicator", "Waarde", "Boekjaar"]] + [
            [k.label, _money(k.value), k.fiscal_year or ""] for k in result.kpis
        ]
        t = Table(rows, colWidths=[7 * cm, 5 * cm, 4 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0fdfa")]),
        ]))
        story.append(t)

    if result.ratios:
        story.append(Paragraph("Ratio-analyse", h2))
        rows = [["Ratio", "Waarde", "Norm", "Signaal"]] + [
            [
                r.label, f"{_x(r.value) if r.unit == 'x' else _pct(r.value)}",
                r.norm, {"green": "Groen", "orange": "Oranje", "red": "Rood", "unknown": "n/b"}[r.traffic_light],
            ] for r in result.ratios
        ]
        t = Table(rows, colWidths=[5 * cm, 3 * cm, 5 * cm, 3 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ]))
        story.append(t)

    if result.risks:
        story.append(Paragraph("Risicoanalyse", h2))
        rows = [["Categorie", "Risico", "Kans", "Impact"]] + [
            [r.category, r.description, r.probability, r.impact] for r in result.risks[:15]
        ]
        t = Table(rows, colWidths=[4 * cm, 8 * cm, 2 * cm, 2 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
        ]))
        story.append(t)

    if result.investment:
        story.append(Paragraph("Investeringsanalyse", h2))
        story.append(Paragraph(
            f"<b>Eindbeoordeling: {result.investment.verdict}</b><br/>{result.investment.verdict_rationale}", body))

    if result.current_events and result.current_events.management_summary:
        story.append(Paragraph(result.current_events.title or "Wat speelt er momenteel binnen dit bedrijf?", h2))
        story.append(Paragraph(result.current_events.management_summary.replace("\n", "<br/>"), body))

    story.append(Spacer(1, 12))
    story.append(Paragraph(
        "Dit rapport is automatisch gegenereerd door YearReport Analyst op basis van het aangeleverde jaarverslag. "
        "AI-output kan fouten bevatten; controleer kerncijfers voordat besluiten worden genomen.", small))

    doc.build(story)
    return buf.getvalue()


# ---------------------------------------------------------------- Word (python-docx)

def export_docx(result: AnalysisResult | dict) -> bytes:
    result = _ensure_model(result)
    from docx import Document as DocxDocument
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt, RGBColor

    d = DocxDocument()
    teal = RGBColor(0x0F, 0x76, 0x6E)

    title = d.add_heading("YearReport Analyst — Finance & Control analyse", level=0)
    for run in title.runs:
        run.font.color.rgb = teal

    profile = result.profile
    meta = d.add_paragraph()
    meta.add_run(f"{profile.company_name or result.filename}").bold = True
    meta.add_run(f"\n{profile.sector or 'Sector n/b'} · {profile.main_activities or ''}\n"
                 f"Gegenereerd op {datetime.utcnow().strftime('%d-%m-%Y %H:%M')}")
    meta.alignment = WD_ALIGN_PARAGRAPH.LEFT

    if profile.employees or profile.countries or profile.strategy_mission:
        d.add_heading("Bedrijfsprofiel", level=1)
        for label, val in [("Medewerkers", profile.employees), ("Landen", profile.countries),
                           ("Strategie en missie", profile.strategy_mission)]:
            if val:
                p = d.add_paragraph(style="List Bullet")
                p.add_run(f"{label}: ").bold = True
                p.add_run(str(val))

    if result.health_score:
        d.add_heading("Financiële Gezondheidsscore", level=1)
        d.add_paragraph(f"Totaalscore: {result.health_score.total:.0f}/100").runs[0].bold = True
        for b in result.health_score.breakdown:
            p = d.add_paragraph(style="List Bullet")
            p.add_run(f"{b.label} ({b.weight:.0%}): {b.score:.0f}/100 — ").bold = True
            p.add_run(b.motivation)

    if result.controller_report:
        d.add_heading("Controller Oordeel", level=1)
        d.add_paragraph(result.controller_report.summary)
        for s in result.controller_report.sections:
            d.add_heading(s.heading, level=2)
            d.add_paragraph(s.content)

    if result.kpis:
        d.add_heading("Kerncijfers (laatste boekjaar)", level=1)
        table = d.add_table(rows=1, cols=3)
        table.style = "Light Grid Accent 1"
        hdr = table.rows[0].cells
        for i, txt in enumerate(["Indicator", "Waarde", "Boekjaar"]):
            hdr[i].text = txt
        for k in result.kpis:
            row = table.add_row().cells
            row[0].text = k.label
            row[1].text = _money(k.value)
            row[2].text = k.fiscal_year or ""

    if result.ratios:
        d.add_heading("Ratio-analyse", level=1)
        table = d.add_table(rows=1, cols=5)
        table.style = "Light Grid Accent 1"
        hdr = table.rows[0].cells
        for i, txt in enumerate(["Ratio", "Waarde", "Normwaarde", "Signaal", "Uitleg"]):
            hdr[i].text = txt
        for r in result.ratios:
            row = table.add_row().cells
            value = _x(r.value) if r.unit == "x" else _pct(r.value)
            row[0].text = r.label
            row[1].text = value
            row[2].text = r.norm
            row[3].text = {"green": "Groen", "orange": "Oranje", "red": "Rood", "unknown": "n/b"}[r.traffic_light]
            row[4].text = r.explanation

    if result.risks:
        d.add_heading("Risicoanalyse", level=1)
        for r in result.risks:
            p = d.add_paragraph(style="List Bullet")
            p.add_run(f"[{r.category}] ").bold = True
            p.add_run(f"{r.description} (Kans: {r.probability}, Impact: {r.impact})")

    if result.swot:
        d.add_heading("SWOT-analyse", level=1)
        for heading, items in [("Strengths", result.swot.strengths), ("Weaknesses", result.swot.weaknesses),
                               ("Opportunities", result.swot.opportunities), ("Threats", result.swot.threats)]:
            if items:
                d.add_heading(heading, level=2)
                for item in items:
                    d.add_paragraph(item, style="List Bullet")

    if result.trends and result.trends.metrics:
        d.add_heading("Trendanalyse", level=1)
        for m in result.trends.metrics:
            arrow = {"up": "▲", "down": "▼", "stable": "▬", "unknown": "•"}[m.direction]
            p = d.add_paragraph(style="List Bullet")
            p.add_run(f"{arrow} {m.label}: ").bold = True
            p.add_run(_pct(m.change_pct) if m.change_pct is not None else "n/b")

    if result.investment:
        d.add_heading("Investeringsanalyse", level=1)
        p = d.add_paragraph()
        p.add_run(f"Eindbeoordeling: {result.investment.verdict}").bold = True
        d.add_paragraph(result.investment.verdict_rationale)
        for heading, items in [("Positieve signalen", result.investment.positive_signals),
                               ("Negatieve signalen", result.investment.negative_signals),
                               ("Belangrijkste aandachtspunten", result.investment.key_considerations)]:
            if items:
                d.add_heading(heading, level=2)
                for item in items:
                    d.add_paragraph(item, style="List Bullet")

    if result.current_events:
        d.add_heading(result.current_events.title or "Wat speelt er momenteel binnen dit bedrijf?", level=1)
        for heading, items in [
            ("Belangrijkste gebeurtenissen", result.current_events.key_events),
            ("Organisatorische veranderingen", result.current_events.organisational_changes),
            ("Fusies en overnames", result.current_events.m_and_a),
            ("Investeringsprojecten", result.current_events.investment_projects),
            ("Duurzaamheidsinitiatieven", result.current_events.sustainability_initiatives),
            ("Bedreigingen vanuit de markt", result.current_events.market_threats),
            ("Verwachte toekomstige ontwikkelingen", result.current_events.expected_developments),
        ]:
            if items:
                d.add_heading(heading, level=2)
                for item in items:
                    d.add_paragraph(item, style="List Bullet")
        if result.current_events.management_summary:
            d.add_heading("Managementsamenvatting", level=2)
            d.add_paragraph(result.current_events.management_summary)

    footer = d.add_paragraph()
    run = footer.add_run("Automatisch gegenereerd door YearReport Analyst. AI-output kan fouten bevatten; "
                         "controleer kerncijfers voordat besluiten worden genomen.")
    run.italic = True
    run.font.size = Pt(8)

    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()


# ---------------------------------------------------------------- Excel (openpyxl)

def export_xlsx(result: AnalysisResult | dict) -> bytes:
    result = _ensure_model(result)
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    header_fill = PatternFill("solid", fgColor="0F766E")
    header_font = Font(color="FFFFFF", bold=True)
    traffic_fills = {
        "green": PatternFill("solid", fgColor="C6EFCE"),
        "orange": PatternFill("solid", fgColor="FFEB9C"),
        "red": PatternFill("solid", fgColor="FFC7CE"),
    }

    # Blad 1: Kerncijfers
    ws = wb.active
    ws.title = "Kerncijfers"
    ws.append(["Indicator"] + [r.fiscal_year for r in result.financials])
    metrics = [
        ("Omzet", "revenue"), ("Brutowinst", "gross_profit"), ("EBIT", "ebit"), ("EBITDA", "ebitda"),
        ("Nettowinst", "net_income"), ("Totaal activa", "total_assets"), ("Eigen vermogen", "equity"),
        ("Vreemd vermogen", "total_liabilities"), ("Kortlopende activa", "current_assets"),
        ("Kortlopende schulden", "current_liabilities"), ("Voorraad", "inventory"),
        ("Operationele kasstroom", "operating_cash_flow"), ("Capex", "capex"),
    ]
    for label, field in metrics:
        ws.append([label] + [getattr(r, field) for r in result.financials])

    # Blad 2: Ratio-overzicht
    ws2 = wb.create_sheet("Ratio's")
    ws2.append(["Ratio", "Categorie", "Boekjaar", "Waarde", "Normwaarde", "Signaal", "Uitleg"])
    for r in result.ratios:
        ws2.append([r.label, r.category, r.fiscal_year, r.value, r.norm,
                    r.traffic_light, r.explanation])
        cell = ws2.cell(row=ws2.max_row, column=6)
        if r.traffic_light in traffic_fills:
            cell.fill = traffic_fills[r.traffic_light]

    # Blad 3: Trends
    ws3 = wb.create_sheet("Trends")
    ws3.append(["Boekjaar", "Omzet", "Nettowinst", "Eigen vermogen", "Vreemd vermogen",
                "Operationele kasstroom", "Vrije kasstroom"])
    for p in result.trends.points:
        ws3.append([p.fiscal_year, p.revenue, p.net_income, p.equity, p.total_liabilities,
                    p.operating_cash_flow, p.free_cash_flow])
    if result.trends.metrics:
        ws3.append([])
        ws3.append(["Metric", "Richting", "Verandering", "Interpretatie"])
        for m in result.trends.metrics:
            ws3.append([m.label, m.direction, m.change_pct, m.interpretation])

    # Blad 4: Risico's
    ws4 = wb.create_sheet("Risico's")
    ws4.append(["Categorie", "Beschrijving", "Kans", "Impact"])
    for r in result.risks:
        ws4.append([r.category, r.description, r.probability, r.impact])

    # Blad 5: SWOT + score
    ws5 = wb.create_sheet("SWOT & Score")
    ws5.append(["Strengths"])
    for item in result.swot.strengths:
        ws5.append([item])
    ws5.append(["Weaknesses"])
    for item in result.swot.weaknesses:
        ws5.append([item])
    ws5.append(["Opportunities"])
    for item in result.swot.opportunities:
        ws5.append([item])
    ws5.append(["Threats"])
    for item in result.swot.threats:
        ws5.append([item])
    if result.health_score:
        ws5.append([])
        ws5.append(["Gezondheidsscore", result.health_score.total])
        ws5.append(["Categorie", "Score", "Gewicht", "Motivatie"])
        for b in result.health_score.breakdown:
            ws5.append([b.label, b.score, b.weight, b.motivation])

    for sheet in wb.worksheets:
        for col_idx, cell in enumerate(sheet[1], start=1):
            if cell.value:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="left")
        for col_idx in range(1, sheet.max_column + 1):
            width = max((len(str(sheet.cell(row=r, column=col_idx).value or ""))
                         for r in range(1, min(sheet.max_row, 60) + 1)), default=10)
            sheet.column_dimensions[get_column_letter(col_idx)].width = min(max(width + 2, 10), 60)
        sheet.freeze_panes = "A2"

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
