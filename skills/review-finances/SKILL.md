---
name: review-finances
description: Produce a Thuto Flow finance report as a PDF for the last six months (total paid, total pending, paid and pending per month, and earnings per course). An Administrator's covers their own company; a SuperAdministrator's covers every company. Use when the user asks about Thuto Flow revenue, payments, unpaid or pending amounts, earnings by course, or a finance report for their company or the platform.
---

# Thuto Flow finance report (PDF)

`get_finance_summary` returns finances for the last six months. What it covers depends on who is signed
in: an Administrator gets their own company's figures only; a SuperAdministrator gets every company's
together (platform-wide). Instructors and students can't call it. The report is delivered as a **PDF** that follows
`references/report-layout.md`, so every report has the same layout: headline figures, a paid/pending
chart and table per month, earnings per course, and points that need attention.

## Workflow

1. Call `get_finance_summary`.
2. **If it is refused** (the user is an instructor or a student), say so plainly: finance reports are
   for Administrators. Don't build the PDF from dashboard data.
   - The figures can't be split another way: an Administrator can't see another company's, and a
     SuperAdministrator's are always all companies together. Say so if a SuperAdministrator asks for
     one company's report.
3. **Quick question** (e.g. "how much is pending?"): answer in the conversation with the numbers, then
   offer the PDF in one line. Anything asking for a report, overview or summary gets the PDF.
4. **Keep the data as returned.** Never edit the figures. Prepare them as
   `references/report-layout.md` describes: fill the six-month window, mark the current month "to date",
   and work out billed amounts and shares.
5. **Write the findings** (rules below): one to three summary paragraphs and zero to four attention points.
6. **Build the PDF** with the layout, colours and section order in `references/report-layout.md`. Use
   whatever PDF tooling is available here (the pdf skill, if present).
   - Name it `thutoflow-finance-report-YYYY-MM-DD.pdf`. Save it where the user asked; otherwise in the
     current working folder, and say where.
   - If the tool returned different key names from those under Data, map them by meaning. Change no values.
7. **Check it.** Open or render the first page and confirm the totals match the tool result.
8. **Reply** with the file path and the headline in two or three lines: total paid, total pending,
   pending share. Don't repeat the whole report in the chat.

## Data

- `total_paid`: received in the period.
- `total_pending`: billed but not yet paid.
- `monthly_data`: per month, `month` (a timestamp such as `2026-11-01T00:00:00+02:00`), `total_paid`
  and `total_pending`. Months with no payments are left out, so a missing month means R 0.
- `course_earnings`: per course, `course__name` and `total_earnings`, highest first.

Work out totals, shares and billed amounts from these figures only.

## Writing the findings

**Summary** (1 to 3 paragraphs, each 1 to 2 sentences):

- The direction of paid revenue over the six months: rising, falling or flat, with the best and worst
  month.
- How pending is moving compared with paid.
- Whether revenue depends on one course (its share of the total).

**Attention** (0 to 4 points, each one sentence with a number):

- Months where pending is high relative to paid, or pending building up month on month.
- One course carrying most of the revenue; courses with little or no income.
- Leave it out when nothing stands out. Don't invent concerns.

Rules:

- Only what the data shows. No forecasts or causes unless the user asks, and then label them as guesses.
- Money in rand as `R 12 500` (space as thousands separator). Percentages to whole numbers.
- If the current month is in the data, don't call its lower figures a drop: the month is not over.
- Plain words, South African English.

## Handling

The PDF's footer marks it confidential. In the findings and the reply, say "your company" for an
Administrator's report and "across the platform" for a SuperAdministrator's, so it is clear whose
figures they are.
