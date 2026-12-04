---
name: review-dashboard
description: Summarise the signed-in user's Thuto Flow dashboard (students, enrolments, revenue, outstanding balances, completion, instructor workload and upcoming lessons for admins; schedule and student progress for instructors; progress and balances for students). Use when the user asks how things are going on Thuto Flow, about enrolments, students, revenue this month, unpaid invoices, upcoming lessons or progress.
---

# Review the Thuto Flow dashboard

`get_dashboard` returns the signed-in user's dashboard. Its `dashboard` field says which kind it is:
`admin`, `instructor` or `student`. Read that field first and report only what that role's dashboard
holds. It is read-only, so call it whenever a question needs it.

## Workflow

1. Call `get_dashboard`.
2. Answer the user's actual question first, in one or two sentences, with the numbers.
3. Then, if they asked for an overview, give the summary for the role (below).
4. Point out what needs attention (below). Keep it to what the data shows.

## Admin dashboard

Data: `kpis` (students, enrolments, revenue this and last month, outstanding balance, pending invoices,
completion rate, lessons in the next 7 days, instructors, unassigned enrolments), `enrolment_status`,
`monthly` (6 months of enrolments and revenue), `top_courses`, `instructor_workload`,
`recent_payments`, `upcoming_lessons`.

Overview, in this order:

1. **Headline:** students, enrolments, revenue this month compared with last month (amount and %
   change).
2. **Money owed:** outstanding balance and number of pending invoices.
3. **Trend:** the 6-month enrolments and revenue, one line on the direction.
4. **Courses:** the top courses.
5. **Delivery:** completion rate, lessons in the next 7 days, instructor workload.

Flag for attention:

- **Unassigned enrolments** above zero: students without an instructor.
- An instructor with far more load than the others, or one with none.
- Revenue this month well below last month. Say if the month is not over yet (today's date vs
  month end) before calling it a drop.
- A large outstanding balance relative to monthly revenue.

## Instructor dashboard

Data: `kpis` (active students, lessons today and this week, lessons and hours this month, completion
rate), `today`, `upcoming`, `weekly_activity` (8 weeks), `weekday_distribution` (Monday first),
`students` with their progress.

Lead with today's lessons (time, student, course), then the week ahead. Flag students whose progress is
clearly behind the others.

## Student dashboard

Data: `kpis` (active and completed courses, lessons done, hours learned, outstanding balance,
certificates, streak in weeks), `next_lesson`, `upcoming_lessons`, `courses` with progress and balances,
`recent` activity, `heatmap` (lessons completed per day over 12 weeks).

Lead with the next lesson, then progress per course and any balance owed. Be encouraging and factual.

## Presenting

- Money in rand: `R 12 500` (space as thousands separator), no cents unless they matter.
- Percentages to whole numbers. Dates as "Tue 8 Dec".
- Use a short table for lists (top courses, workload, upcoming lessons) of more than three rows.
- For trends over time (monthly revenue, weekly activity), a chart is clearer than a table when a
  chart tool is available.
- Never invent a number. If a field is missing or empty, say so.
- The dashboard holds personal data (student names, balances). Keep it in the conversation; don't put it
  anywhere shared unless the user asks.

For a finance report (paid and pending per month, earnings per course) for an Administrator's company,
or across all companies for a SuperAdministrator, use the `review-finances` skill.
