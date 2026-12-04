#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab>=4.0"]
# ///
"""Build the Thuto Flow finance report PDF from get_finance_summary data.

Usage:
    python finance_report.py --data finance.json --out thutoflow-finance-report.pdf \
        --summary "Two or three sentences of headline findings." \
        --attention "One point that needs attention." --attention "Another." \
        --scope "Platform-wide"

finance.json is the result of the get_finance_summary tool, saved as it was returned.
--scope labels whose finances these are (a company's name, or "Platform-wide"; default "Company").
Months missing from the data (no payments) are shown as zero; the current month is marked "to date".
Needs reportlab (pip install reportlab, or run with `uv run`).
"""

import argparse
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from xml.sax.saxutils import escape

try:
    from reportlab.graphics.charts.barcharts import VerticalBarChart
    from reportlab.graphics.shapes import Drawing, Rect, String
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        BaseDocTemplate, Frame, KeepTogether, NextPageTemplate, PageTemplate, Paragraph, Spacer, Table,
        TableStyle,
    )
except ImportError:
    sys.exit("reportlab is not installed. Install it with: pip install reportlab")

# Thuto Flow palette
BRAND = colors.HexColor("#0B4A6F")       # header band, matches the app header
BRAND_DARK = colors.HexColor("#083A57")
PAID = colors.HexColor("#0F766E")
PAID_SOFT = colors.HexColor("#8CC7C1")    # current month (not over yet)
PENDING = colors.HexColor("#D97706")
PENDING_SOFT = colors.HexColor("#F2C48A")
INK = colors.HexColor("#1F2937")
MUTED = colors.HexColor("#6B7280")
RULE = colors.HexColor("#E5E7EB")
TINT = colors.HexColor("#F5F7F9")
AMBER_TINT = colors.HexColor("#FFF7ED")
AMBER_RULE = colors.HexColor("#FBD9A9")
WHITE = colors.white

FONT, BOLD = "Helvetica", "Helvetica-Bold"
PAGE_W, PAGE_H = A4
MARGIN = 18 * mm
CONTENT_W = PAGE_W - 2 * MARGIN
BAND_H = 34 * mm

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


def share(part, whole):
    return float(Decimal(part) / Decimal(whole)) if whole else 0.0


def hexval(c):
    return "#" + c.hexval()[2:]


# ---------- styles ----------

def styles():
    def ps(name, **kw):
        base = dict(fontName=FONT, fontSize=9.5, leading=13, textColor=INK)
        base.update(kw)
        return ParagraphStyle(name, **base)

    return {
        "h2": ps("h2", fontName=BOLD, fontSize=12, leading=15, spaceBefore=16, spaceAfter=7),
        "body": ps("body", fontSize=10, leading=14.5),
        "cell": ps("cell", fontSize=9, leading=11.5),
        "cell_muted": ps("cellm", fontSize=9, leading=11.5, textColor=MUTED),
        "num": ps("num", fontSize=9, leading=11.5, alignment=TA_RIGHT),
        "kpi_label": ps("kl", fontName=BOLD, fontSize=7.5, leading=9, textColor=MUTED),
        "kpi_value": ps("kv", fontName=BOLD, fontSize=19, leading=23),
        "kpi_sub": ps("ks", fontSize=8, leading=10, textColor=MUTED),
        "box_title": ps("bt", fontName=BOLD, fontSize=8, leading=10, textColor=MUTED),
        "note": ps("note", fontSize=7.5, leading=9.5, textColor=MUTED, spaceBefore=4),
    }


# ---------- building blocks ----------

def section(title, st):
    """Section heading with a short brand-coloured rule underneath."""
    d = Drawing(CONTENT_W, 3)
    d.add(Rect(0, 0, 14 * mm, 2, fillColor=BRAND, strokeColor=None))
    return [Paragraph(title, st["h2"]), d, Spacer(1, 6)]


def kpi_row(st, paid, pending):
    billed = paid + pending
    cards = [
        ("TOTAL PAID", rand(paid), PAID, f"{pct(paid, billed)} of {rand(billed)} billed"),
        ("TOTAL PENDING", rand(pending), PENDING, "Billed, not yet paid"),
        ("PENDING SHARE", pct(pending, billed), BRAND, "Of everything billed"),
    ]
    gap = 5 * mm
    card_w = (CONTENT_W - 2 * gap) / 3
    cells, widths = [], []
    for i, (label, value, colour, sub) in enumerate(cards):
        cells.append([
            Paragraph(label, st["kpi_label"]),
            Spacer(1, 3),
            Paragraph(f'<font color="{hexval(colour)}">{value}</font>', st["kpi_value"]),
            Paragraph(escape(sub), st["kpi_sub"]),
        ])
        widths.append(card_w)
        if i < len(cards) - 1:
            cells.append("")
            widths.append(gap)
    t = Table([cells], colWidths=widths)
    style = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 11), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 11),
    ]
    for i, (_, _, colour, _) in enumerate(cards):
        col = i * 2
        style += [
            ("BACKGROUND", (col, 0), (col, 0), TINT),
            ("LINEBEFORE", (col, 0), (col, 0), 3, colour),
        ]
    t.setStyle(TableStyle(style))
    return t


def summary_box(paragraphs, st):
    rows = [[Paragraph("SUMMARY", st["box_title"])]]
    rows += [[Paragraph(escape(p), st["body"])] for p in paragraphs]
    t = Table(rows, colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TINT),
        ("LINEBEFORE", (0, 0), (0, -1), 3, BRAND),
        ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, 0), 9), ("BOTTOMPADDING", (0, -1), (-1, -1), 10),
    ]))
    return t


def _dot(colour):
    from reportlab.graphics.shapes import Circle
    d = Drawing(8, 12)
    d.add(Circle(3, 7, 2.6, fillColor=colour, strokeColor=None))
    return d


def attention_box(points, st):
    dot = lambda: _dot(PENDING)
    rows = [[dot(), Paragraph(escape(p), st["body"])] for p in points]
    t = Table(rows, colWidths=[10 * mm, CONTENT_W - 10 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AMBER_TINT),
        ("BOX", (0, 0), (-1, -1), 0.6, AMBER_RULE),
        ("LINEBEFORE", (0, 0), (0, -1), 3, PENDING),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, AMBER_RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (0, -1), 12), ("RIGHTPADDING", (0, 0), (0, -1), 0),
        ("LEFTPADDING", (1, 0), (1, -1), 2), ("RIGHTPADDING", (1, 0), (1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def nice_max(value):
    """Round the axis maximum up to 1, 2, 2.5 or 5 x 10^n so gridlines land on round numbers."""
    v = float(value)
    if v <= 0:
        return 1000.0
    mag = 10 ** (len(str(int(v))) - 1)
    for step in (1, 2, 2.5, 5, 10):
        if v <= step * mag:
            return step * mag
    return 10 * mag


def short_rand(v):
    v = float(v)
    if v >= 1_000_000:
        return f"R {v / 1_000_000:.1f}m".replace(".0m", "m")
    if v >= 1000:
        return f"R {v / 1000:.1f}k".replace(".0k", "k")
    return f"R {v:.0f}"


def chart(months):
    width, height = CONTENT_W, 64 * mm
    d = Drawing(width, height)

    # legend, top right
    lx = width - 62 * mm
    for i, (colour, label) in enumerate(((PAID, "Paid"), (PENDING, "Pending"))):
        x = lx + i * 22 * mm
        d.add(Rect(x, height - 8, 7, 7, fillColor=colour, strokeColor=None, rx=1.5, ry=1.5))
        d.add(String(x + 10, height - 7, label, fontName=FONT, fontSize=8, fillColor=INK))
    if any(m[3] for m in months):
        x = lx + 44 * mm
        d.add(Rect(x, height - 8, 7, 7, fillColor=PAID_SOFT, strokeColor=None, rx=1.5, ry=1.5))
        d.add(String(x + 10, height - 7, "To date", fontName=FONT, fontSize=8, fillColor=INK))
    d.add(String(0, height - 7, "Paid and pending per month", fontName=BOLD, fontSize=8.5, fillColor=MUTED))

    bc = VerticalBarChart()
    bc.x, bc.y = 16 * mm, 8 * mm
    bc.width, bc.height = width - bc.x, height - 17 * mm
    bc.data = [[float(m[1]) for m in months], [float(m[2]) for m in months]]
    top = nice_max(max([max(s) for s in bc.data] + [0]))
    bc.valueAxis.valueMin, bc.valueAxis.valueMax = 0, top
    bc.valueAxis.valueStep = top / 4
    bc.valueAxis.labelTextFormat = short_rand
    bc.valueAxis.labels.fontName, bc.valueAxis.labels.fontSize = FONT, 7.5
    bc.valueAxis.labels.fillColor = MUTED
    bc.valueAxis.strokeColor = None
    bc.valueAxis.visibleGrid = True
    bc.valueAxis.gridStrokeColor, bc.valueAxis.gridStrokeWidth = RULE, 0.6
    bc.valueAxis.visibleTicks = False

    names = [m[0] + (" (to date)" if m[3] else "") for m in months]
    bc.categoryAxis.categoryNames = names
    bc.categoryAxis.labels.fontName, bc.categoryAxis.labels.fontSize = FONT, 7.5
    bc.categoryAxis.labels.fillColor = MUTED
    bc.categoryAxis.labels.dy = -3
    bc.categoryAxis.strokeColor, bc.categoryAxis.strokeWidth = colors.HexColor("#CBD5E1"), 0.8
    bc.categoryAxis.visibleTicks = False

    bc.bars.strokeColor = None
    bc.bars[0].fillColor, bc.bars[1].fillColor = PAID, PENDING
    for i, m in enumerate(months):
        if m[3]:  # month not over: lighter bars
            bc.bars[(0, i)].fillColor = PAID_SOFT
            bc.bars[(1, i)].fillColor = PENDING_SOFT
    bc.groupSpacing, bc.barSpacing = 14, 2
    d.add(bc)
    return d


def bar_cell(fraction, colour, width=30 * mm):
    """A small horizontal share bar for table cells."""
    d = Drawing(width, 8)
    d.add(Rect(0, 1.5, width, 5, fillColor=RULE, strokeColor=None, rx=2.5, ry=2.5))
    if fraction > 0:
        d.add(Rect(0, 1.5, max(width * min(fraction, 1), 3), 5, fillColor=colour, strokeColor=None,
                   rx=2.5, ry=2.5))
    return d


def table(rows, widths, numeric_from, total_row=False, zebra=True, extra=()):
    t = Table(rows, colWidths=widths, repeatRows=1)
    style = [
        ("FONTNAME", (0, 0), (-1, 0), BOLD), ("FONTSIZE", (0, 0), (-1, 0), 7.5),
        ("TEXTCOLOR", (0, 0), (-1, 0), MUTED),
        ("FONTNAME", (0, 1), (-1, -1), FONT), ("FONTSIZE", (0, 1), (-1, -1), 9),
        ("TEXTCOLOR", (0, 1), (-1, -1), INK),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, INK),
        ("ALIGN", (numeric_from, 0), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    body_end = len(rows) - (2 if total_row else 1)
    if zebra:
        for r in range(2, body_end + 1, 2):
            style.append(("BACKGROUND", (0, r), (-1, r), TINT))
    style.append(("LINEBELOW", (0, body_end), (-1, body_end), 0.4, RULE))
    if total_row:
        style += [("LINEABOVE", (0, -1), (-1, -1), 0.8, INK), ("FONTNAME", (0, -1), (-1, -1), BOLD),
                  ("TOPPADDING", (0, -1), (-1, -1), 7), ("BOTTOMPADDING", (0, -1), (-1, -1), 7)]
    t.setStyle(TableStyle(style + list(extra)))
    return t


# ---------- pages ----------

def page_decorations(period, scope):
    generated = f"Generated {date.today().day} {date.today():%B %Y}"

    def first(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(BRAND)
        canvas.rect(0, PAGE_H - BAND_H, PAGE_W, BAND_H, stroke=0, fill=1)
        canvas.setFillColor(BRAND_DARK)
        canvas.rect(0, PAGE_H - BAND_H, PAGE_W, 1.2 * mm, stroke=0, fill=1)
        # wordmark
        canvas.setFillColor(WHITE)
        canvas.setFont(BOLD, 11)
        canvas.drawString(MARGIN, PAGE_H - 11 * mm, "thuto")
        canvas.setFont("Helvetica-Oblique", 11)
        canvas.drawString(MARGIN + canvas.stringWidth("thuto", BOLD, 11), PAGE_H - 11 * mm, "flow")
        canvas.setFont(FONT, 8)
        canvas.setFillColor(colors.HexColor("#B9D3E2"))
        canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 11 * mm, f"{scope.upper()} · CONFIDENTIAL")
        # title
        canvas.setFillColor(WHITE)
        canvas.setFont(BOLD, 21)
        canvas.drawString(MARGIN, PAGE_H - 23 * mm, "Finance report")
        canvas.setFont(FONT, 9.5)
        canvas.setFillColor(colors.HexColor("#D6E6F0"))
        canvas.drawString(MARGIN, PAGE_H - 29.5 * mm, f"{period}  ·  {generated}")
        canvas.restoreState()
        footer(canvas, doc)

    def later(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(BRAND)
        canvas.rect(0, PAGE_H - 4 * mm, PAGE_W, 4 * mm, stroke=0, fill=1)
        canvas.setFont(FONT, 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(MARGIN, PAGE_H - 11 * mm, f"Thuto Flow finance report  ·  {period}")
        canvas.restoreState()
        footer(canvas, doc)

    return first, later


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN, 14 * mm, PAGE_W - MARGIN, 14 * mm)
    canvas.setFont(FONT, 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN, 10 * mm, "Thuto Flow  ·  Confidential: business financial data")
    canvas.drawRightString(PAGE_W - MARGIN, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build(args):
    paid, pending, months, courses = load(args.data)
    st = styles()
    period = f"{months[0][0]} – {months[-1][0]}" if months else "Last six months"

    story = [NextPageTemplate("later"), kpi_row(st, paid, pending)]
    if args.summary:
        story += [Spacer(1, 10), summary_box(args.summary, st)]

    if months:
        rows = [["MONTH", "PAID", "PENDING", "BILLED", "PENDING SHARE"]]
        for label, p, q, current in months:
            rows.append([label + (" *" if current else ""), rand(p), rand(q), rand(p + q), pct(q, p + q)])
        mp, mq = sum(m[1] for m in months), sum(m[2] for m in months)
        rows.append(["Total", rand(mp), rand(mq), rand(mp + mq), pct(mq, mp + mq)])
        extra = [("TEXTCOLOR", (1, 1), (1, -1), PAID), ("TEXTCOLOR", (2, 1), (2, -1), PENDING)]
        block = section("By month", st) + [
            chart(months), Spacer(1, 8),
            table(rows, [40 * mm, 34 * mm, 34 * mm, 34 * mm, CONTENT_W - 142 * mm], 1, total_row=True,
                  extra=extra),
        ]
        if any(m[3] for m in months):
            block.append(Paragraph("* Month not over yet: figures to date.", st["note"]))
        story += block

    if courses:
        total = sum(c[1] for c in courses) or paid
        bar_w = 24 * mm
        rows = [["#", "COURSE", "PAID", "SHARE OF PAID", ""]]
        for i, (name, amount) in enumerate(courses, 1):
            f = share(amount, total)
            rows.append([str(i), Paragraph(escape(name), st["cell"] if amount else st["cell_muted"]),
                         rand(amount), bar_cell(f, PAID, bar_w), pct(amount, total)])
        widths = [9 * mm, CONTENT_W - 9 * mm - 28 * mm - (bar_w + 6 * mm) - 14 * mm, 28 * mm, bar_w + 6 * mm,
                  14 * mm]
        extra = [("SPAN", (3, 0), (4, 0)), ("ALIGN", (3, 0), (3, 0), "RIGHT"),
                 ("ALIGN", (3, 1), (3, -1), "LEFT"), ("RIGHTPADDING", (3, 0), (3, -1), 0),
                 ("TEXTCOLOR", (0, 1), (0, -1), MUTED)]
        story += [KeepTogether(section("By course", st) + [table(rows, widths, 2, extra=extra)])]

    if args.attention:
        story += [KeepTogether(section("Needs attention", st) + [attention_box(args.attention, st)])]

    first, later = page_decorations(period, args.scope)
    doc = BaseDocTemplate(args.out, pagesize=A4, title="Thuto Flow finance report", author="Thuto Flow",
                          leftMargin=MARGIN, rightMargin=MARGIN, topMargin=MARGIN, bottomMargin=20 * mm)
    first_frame = Frame(MARGIN, 20 * mm, CONTENT_W, PAGE_H - BAND_H - 8 * mm - 20 * mm, id="first",
                        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    later_frame = Frame(MARGIN, 20 * mm, CONTENT_W, PAGE_H - 16 * mm - 20 * mm, id="later",
                        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate("first", [first_frame], onPage=first),
                          PageTemplate("later", [later_frame], onPage=later)])
    doc.build(story)
    print(args.out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", required=True, help="get_finance_summary result saved as JSON")
    ap.add_argument("--out", default="thutoflow-finance-report.pdf")
    ap.add_argument("--scope", default="Company",
                    help='Whose finances these are: a company name, or "Platform-wide" (default "Company")')
    ap.add_argument("--summary", action="append", default=[], help="A paragraph of findings (repeatable)")
    ap.add_argument("--attention", action="append", default=[], help="A point that needs attention (repeatable)")
    build(ap.parse_args())
