#!/usr/bin/env python3
"""Build the Thuto Flow finance report PDF from get_finance_summary data.

Usage:
    python finance_report.py --data finance.json --out thutoflow-finance-report.pdf \
        --summary "Two or three sentences of headline findings." \
        --attention "One point that needs attention." --attention "Another."

finance.json is the result of the get_finance_summary tool, saved as it was returned.
Months missing from the data (no payments) are shown as zero; the current month is marked "to date".
Needs reportlab (pip install reportlab).
"""

import argparse
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from xml.sax.saxutils import escape

try:
    from reportlab.graphics.charts.barcharts import VerticalBarChart
    from reportlab.graphics.charts.legends import Legend
    from reportlab.graphics.shapes import Drawing, String
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        KeepTogether, ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
    )
except ImportError:
    sys.exit("reportlab is not installed. Install it with: pip install reportlab")

PAID = colors.HexColor("#0F766E")
PENDING = colors.HexColor("#D97706")
INK = colors.HexColor("#1F2937")
MUTED = colors.HexColor("#6B7280")
RULE = colors.HexColor("#E5E7EB")
TINT = colors.HexColor("#F3F4F6")

MONTH_KEYS = ("month", "label", "period", "date", "name")
PAID_KEYS = ("paid", "total_paid", "amount_paid", "revenue")
PENDING_KEYS = ("pending", "total_pending", "amount_pending", "outstanding")
COURSE_KEYS = ("course__name", "course_name", "course", "name", "title")
EARN_KEYS = ("total_earnings", "earnings", "total", "amount", "total_paid", "paid", "revenue")
WINDOW = 6  # get_finance_summary covers the last six months


# ---------- data ----------

def num(value):
    if value is None:
        return Decimal(0)
    try:
        return Decimal(str(value).replace(",", "").replace("R", "").strip() or "0")
    except InvalidOperation:
        sys.exit(f"Not a number: {value!r}")


def pick(row, keys, what):
    for k in keys:
        if k in row:
            return row[k]
    sys.exit(f"Could not find the {what} in {sorted(row)}; expected one of {list(keys)}. "
             "Rename the field in the JSON file and run again.")


def find_summary(obj):
    """The tool result may be wrapped (e.g. {"result": {...}}); find the dict with total_paid."""
    if isinstance(obj, dict):
        if "total_paid" in obj:
            return obj
        for v in obj.values():
            found = find_summary(v)
            if found:
                return found
    if isinstance(obj, list):
        for v in obj:
            found = find_summary(v)
            if found:
                return found
    if isinstance(obj, str):
        try:
            return find_summary(json.loads(obj))
        except ValueError:
            return None
    return None


def month_start(label):
    """'2026-11-01T00:00:00+02:00' or '2026-11' -> date(2026, 11, 1); None if not a date."""
    text = str(label).strip()
    try:
        return date(int(text[0:4]), int(text[5:7]), 1)
    except (ValueError, IndexError):
        return None


def add_months(d, n):
    y, m = divmod(d.year * 12 + d.month - 1 + n, 12)
    return date(y, m + 1, 1)


def load(path):
    """Returns paid, pending, months [(label, paid, pending, is_current)], courses [(name, amount)]."""
    with open(path, encoding="utf-8") as f:
        data = find_summary(json.load(f))
    if not data:
        sys.exit("No total_paid found: is this the get_finance_summary result?")
    rows = []
    for row in data.get("monthly_data") or []:
        rows.append((pick(row, MONTH_KEYS, "month"), num(pick(row, PAID_KEYS, "paid amount")),
                     num(pick(row, PENDING_KEYS, "pending amount"))))
    this_month = date.today().replace(day=1)
    starts = [month_start(r[0]) for r in rows]
    if rows and all(starts):
        # The tool leaves out months with no payments: show the full six-month window, gaps as zero.
        by_month = {}
        for start, (_, p, q) in zip(starts, rows):
            old = by_month.get(start, (Decimal(0), Decimal(0)))
            by_month[start] = (old[0] + p, old[1] + q)
        last = max(max(starts), this_month)
        window = [add_months(last, i) for i in range(-(WINDOW - 1), 1)]
        window = [m for m in window if m >= min(min(starts), window[0])]
        months = [(f"{m:%b %Y}", *by_month.get(m, (Decimal(0), Decimal(0))), m == this_month) for m in window]
    else:
        months = [(str(label), p, q, False) for label, p, q in rows]
    courses = []
    for row in data.get("course_earnings") or []:
        name = " ".join(str(pick(row, COURSE_KEYS, "course name")).split())
        courses.append((name, num(pick(row, EARN_KEYS, "course earnings"))))
    courses.sort(key=lambda c: c[1], reverse=True)
    return num(data.get("total_paid")), num(data.get("total_pending")), months, courses


# ---------- formatting ----------

def rand(value):
    v = Decimal(value)
    text = f"{v:,.2f}" if v and abs(v) < 1000 and v != v.to_integral() else f"{v:,.0f}"
    return "R " + text.replace(",", " ")


def pct(part, whole):
    return f"{(Decimal(part) / Decimal(whole) * 100):.0f}%" if whole else "–"


# ---------- layout ----------

def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("title", parent=base["Title"], fontName="Helvetica-Bold", fontSize=20,
                                leading=24, alignment=0, textColor=INK, spaceAfter=2),
        "sub": ParagraphStyle("sub", parent=base["Normal"], fontSize=9.5, textColor=MUTED, spaceAfter=10),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=12.5,
                             textColor=INK, spaceBefore=14, spaceAfter=6),
        "body": ParagraphStyle("body", parent=base["Normal"], fontSize=10, leading=14.5, textColor=INK,
                              spaceAfter=5),
        "cell": ParagraphStyle("cell", parent=base["Normal"], fontSize=9, leading=11.5, textColor=INK),
        "num": ParagraphStyle("num", parent=base["Normal"], fontSize=9, leading=11.5, textColor=INK,
                              alignment=TA_RIGHT),
        "kpi_label": ParagraphStyle("kl", parent=base["Normal"], fontSize=8.5, textColor=MUTED),
        "kpi_value": ParagraphStyle("kv", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=16,
                                    leading=20, textColor=INK),
        "note": ParagraphStyle("note", parent=base["Normal"], fontSize=8, textColor=MUTED, spaceBefore=4),
    }


def kpi_row(st, paid, pending):
    cells = []
    for label, value, colour in (("Total paid", rand(paid), PAID), ("Total pending", rand(pending), PENDING),
                                 ("Pending share of billed", pct(pending, paid + pending), INK)):
        cells.append([Paragraph(label, st["kpi_label"]),
                      Paragraph(f'<font color="{colour.hexval()}">{value}</font>'.replace("0x", "#"),
                                st["kpi_value"])])
    t = Table([cells], colWidths=[58 * mm] * 3)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TINT),
        ("LINEBEFORE", (1, 0), (-1, -1), 4, colors.white),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10), ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def chart(months):
    width, height = 174 * mm, 62 * mm
    d = Drawing(width, height)
    bc = VerticalBarChart()
    bc.x, bc.y, bc.width, bc.height = 22 * mm, 10 * mm, width - 26 * mm, height - 20 * mm
    bc.data = [[float(m[1]) for m in months], [float(m[2]) for m in months]]
    bc.categoryAxis.categoryNames = [m[0] for m in months]
    bc.categoryAxis.labels.fontSize = 7.5
    bc.categoryAxis.labels.fillColor = MUTED
    bc.categoryAxis.strokeColor = RULE
    bc.valueAxis.valueMin = 0
    bc.valueAxis.labels.fontSize = 7.5
    bc.valueAxis.labels.fillColor = MUTED
    bc.valueAxis.labelTextFormat = lambda v: rand(v)
    bc.valueAxis.strokeColor = None
    bc.valueAxis.visibleGrid = True
    bc.valueAxis.gridStrokeColor = RULE
    bc.bars[0].fillColor, bc.bars[1].fillColor = PAID, PENDING
    bc.bars.strokeColor = None
    bc.groupSpacing, bc.barSpacing = 8, 1
    d.add(bc)
    lg = Legend()
    lg.x, lg.y = width - 48 * mm, height - 3 * mm
    lg.alignment, lg.columnMaximum, lg.fontSize = "right", 1, 8
    lg.colorNamePairs = [(PAID, "Paid"), (PENDING, "Pending")]
    lg.dxTextSpace, lg.deltax = 3, 50
    d.add(lg)
    d.add(String(0, height - 3 * mm, "Paid and pending per month", fontSize=8.5, fillColor=MUTED))
    return d


def table(rows, widths, numeric_from, total_row=False):
    t = Table(rows, colWidths=widths, repeatRows=1)
    style = [
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, 0), 8.5),
        ("TEXTCOLOR", (0, 0), (-1, 0), MUTED),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, INK),
        ("LINEBELOW", (0, 1), (-1, -1), 0.4, RULE),
        ("ALIGN", (numeric_from, 0), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if total_row:
        style += [("LINEABOVE", (0, -1), (-1, -1), 0.8, INK), ("BACKGROUND", (0, -1), (-1, -1), TINT)]
    t.setStyle(TableStyle(style))
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 10 * mm, "Thuto Flow · Confidential: business financial data")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build(args):
    paid, pending, months, courses = load(args.data)
    st = styles()
    period = f"{months[0][0]} – {months[-1][0]}" if months else "Last six months"
    story = [
        Paragraph("Thuto Flow finance report", st["title"]),
        Paragraph(f"Platform-wide · {escape(period)} · Generated {date.today().day} {date.today():%B %Y}", st["sub"]),
        kpi_row(st, paid, pending),
    ]
    if args.summary:
        story += [Spacer(1, 10)] + [Paragraph(escape(p), st["body"]) for p in args.summary]

    if months:
        story += [Paragraph("By month", st["h2"]), chart(months), Spacer(1, 6)]
        rows = [["Month", "Paid", "Pending", "Billed", "Pending share"]]
        for label, p, q, current in months:
            if current:
                label += " *"
            rows.append([label, rand(p), rand(q), rand(p + q), pct(q, p + q)])
        mp, mq = sum(m[1] for m in months), sum(m[2] for m in months)
        rows.append(["Total", rand(mp), rand(mq), rand(mp + mq), pct(mq, mp + mq)])
        story.append(table(rows, [44 * mm, 34 * mm, 34 * mm, 34 * mm, 28 * mm], 1, total_row=True))
        if any(m[3] for m in months):
            story.append(Paragraph("* Month not yet over: figures to date.", st["note"]))

    if courses:
        rows = [["#", "Course", "Paid", "Share of paid"]]
        total = sum(c[1] for c in courses) or paid
        for i, (name, amount) in enumerate(courses, 1):
            rows.append([str(i), Paragraph(escape(name), st["cell"]), rand(amount), pct(amount, total)])
        story += [KeepTogether([Paragraph("By course", st["h2"]),
                                table(rows, [10 * mm, 104 * mm, 34 * mm, 26 * mm], 2)])]

    if args.attention:
        items = [ListItem(Paragraph(escape(a), st["body"]), leftIndent=12) for a in args.attention]
        story += [KeepTogether([Paragraph("Needs attention", st["h2"]),
                                ListFlowable(items, bulletType="bullet", start="•", leftIndent=12)])]

    doc = SimpleDocTemplate(args.out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=18 * mm, bottomMargin=18 * mm, title="Thuto Flow finance report",
                            author="Thuto Flow")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(args.out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", required=True, help="get_finance_summary result saved as JSON")
    ap.add_argument("--out", default="thutoflow-finance-report.pdf")
    ap.add_argument("--summary", action="append", default=[], help="A paragraph of findings (repeatable)")
    ap.add_argument("--attention", action="append", default=[], help="A point that needs attention (repeatable)")
    build(ap.parse_args())
