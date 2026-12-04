# Finance report layout

Every finance report uses this layout so reports look the same from month to month. Page: A4 portrait,
18 mm side margins, Helvetica throughout.

## Preparing the figures

- The tool result may be wrapped (for example `{"result": {...}}`). Use the object that holds `total_paid`.
- Show a full six-month window ending with the later of the current month and the newest month in the
  data. Months the tool leaves out had no payments: show them as R 0 paid and R 0 pending.
- If two rows fall in the same month, add them together.
- Mark the current month "to date": it is not over yet.
- Label months as `Nov 2026`. The period is the first and last month, such as `Jun 2026 – Nov 2026`.
- Billed = paid + pending. Pending share = pending ÷ billed.
- Sort courses by earnings, highest first.
- Money: `R 12 500` (space as thousands separator). Show cents only for amounts under R 1 000 that
  have them. Percentages to whole numbers; show `–` when dividing by zero.

## Palette

| Use | Colour |
|---|---|
| Brand (header band, section rules) | `#0B4A6F` |
| Brand dark (line under the band) | `#083A57` |
| Paid | `#0F766E` |
| Paid, current month | `#8CC7C1` |
| Pending | `#D97706` |
| Pending, current month | `#F2C48A` |
| Text | `#1F2937` |
| Muted text | `#6B7280` |
| Rules and gridlines | `#E5E7EB` |
| Tint (cards, zebra rows) | `#F5F7F9` |
| Attention box fill / border | `#FFF7ED` / `#FBD9A9` |

## First page header

A full-width brand-coloured band 34 mm tall across the top, with a 1.2 mm brand-dark line along its
bottom edge. Inside it:

- Top left: the wordmark "thuto" in bold followed by "flow" in italic, white, 11 pt.
- Top right: `<SCOPE> · CONFIDENTIAL` in capitals, 8 pt, light blue (`#B9D3E2`). The scope is
  "Platform-wide" for a SuperAdministrator, otherwise the company's name, or "Company" if it is unknown.
- "Finance report" in white bold, 21 pt.
- Under it, `<period>  ·  Generated <day> <Month> <year>`, 9.5 pt, pale blue (`#D6E6F0`).

## Later pages

A 4 mm brand band at the very top, then `Thuto Flow finance report  ·  <period>` in muted 7.5 pt text.

## Footer (every page)

A thin rule, then `Thuto Flow  ·  Confidential: business financial data` on the left and `Page N` on
the right, muted 7.5 pt.

## Sections, in order

Section headings are bold 12 pt with a short brand-coloured bar (14 mm × 2 pt) beneath.

1. **Headline cards**: three equal tinted cards in a row, each with a 3 pt coloured stripe on its left:
   - TOTAL PAID (paid colour): the amount, then `<paid share>% of <billed> billed`.
   - TOTAL PENDING (pending colour): the amount, then "Billed, not yet paid".
   - PENDING SHARE (brand colour): the percentage, then "Of everything billed".

   Small muted capital label, value in bold 19 pt in the card's colour, muted 8 pt line underneath.
2. **Summary**: a tinted box with a 3 pt brand stripe on the left, titled SUMMARY, holding the
   summary paragraphs. Leave it out if there are none.
3. **By month**:
   - A grouped bar chart titled "Paid and pending per month", with paid and pending bars side by side
     for each month. Legend top right: Paid, Pending, and "To date" if the current month is shown. The
     current month's bars use the lighter colours and its label reads `<month> (to date)`. The value
     axis starts at 0 and is rounded up to 1, 2, 2.5 or 5 × 10ⁿ with four light gridlines, labelled
     `R 25k` or `R 1.5m`.
   - A table with the columns MONTH, PAID, PENDING, BILLED and PENDING SHARE. Numbers are right-aligned,
     paid in the paid colour and pending in the pending colour, with zebra rows and a bold Total row.
     Mark the current month with ` *` and add the note "* Month not over yet: figures to date."
4. **By course**: a table with the columns #, COURSE, PAID and SHARE OF PAID. The share column has a
   small horizontal bar in the paid colour on a light track, plus the percentage. Courses with R 0 are
   shown in muted text. Keep the table on one page where it fits.
5. **Needs attention**: only when there are attention points. A pale amber box with an amber border and
   a 3 pt pending-coloured stripe on the left. Each point is one row with an amber dot, and thin rules
   separate the rows.

Set the PDF's document title to "Thuto Flow finance report" and its author to "Thuto Flow".
