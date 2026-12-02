# Thuto Flow plugin for Claude

Build and manage [Thuto Flow](https://thutoflow.com) courses with Claude: create courses and lessons,
organise categories and required documents, and check enrolments and finances.

The plugin connects Claude to the Thuto Flow MCP server (`https://mcp.thutoflow.com/mcp`) and adds a set of
skills. Each skill teaches Claude how to do a Thuto Flow task well with the server's tools: which tools to
call and in what order, what to check first, what to confirm with you before anything is written, and how
to report back.

It replaces the Thuto Flow custom connector: installing the plugin is all you need. If you added the
custom connector before, remove it so Claude doesn't see the same tools twice.

## Requirements

- **A Thuto Flow account.** Every read and change goes through the Thuto Flow server, signed in as you.
- **The right role** for the task:

  | Task | Role needed |
  | --- | --- |
  | Create or edit courses, lessons, categories and document types | Administrator |
  | Dashboard | Any signed-in user (Administrator, instructor or student; the content depends on the role) |
  | Platform-wide finance report | SuperAdministrator |

- **For the finance PDF only:** Python 3 and the `reportlab` library (`pip install reportlab`). Claude
  installs it when it is missing.

## Skills

| Skill | What it does | Try saying |
| --- | --- | --- |
| `create-course` | Creates a course: details, price and billing, duration, categories, required documents, description, and optional lessons. Checks for duplicates first and confirms before creating. | "Create a 5-day Code 10 licence course for R 6 500" |
| `edit-course` | Changes a course's name, description, price, duration, categories, required documents or image, showing a before → after first. | "Raise the AWS Cloud Practitioner price to R 3 000" |
| `manage-lessons` | Adds, writes, edits and reorders lessons, including the lesson content (HTML, with optional diagrams). | "Add six lessons to the SQL course, outlines for now" |
| `manage-categories-and-documents` | Lists, creates and tidies course categories and the document types students upload, and attaches them to courses. | "Make a medical report mandatory for the Code 14 course" |
| `review-dashboard` | Summarises your dashboard and points out what needs attention: enrolments, revenue, balances owed, instructor workload, upcoming lessons, student progress. | "How are enrolments looking this month?" |
| `review-finances` | Builds a one-page PDF finance report for the last six months: paid and pending per month with a chart, earnings per course, and points that need attention. | "Give me a finance report" |

Claude picks the right skill from what you ask; you don't need to name it.

## How it behaves

- **Asks before writing.** Course and lesson changes are live for students straight away, so Claude
  shows you what it will create or change and waits for your yes.
- **Reuses before it creates.** Existing courses, categories and document types are searched first so
  nothing is duplicated.
- **Uses only your facts.** Course descriptions and lessons don't invent prices, pass rates,
  accreditations or instructor names. Content that needs an expert check (other languages, legal or
  safety rules) is flagged for review.
- **Keeps your data private.** Dashboard and finance figures stay in the conversation, and the finance
  PDF is saved locally. Nothing is shared or uploaded unless you ask.
- **Writes in South African English** and shows money in rand, e.g. `R 12 500`.

## Limits

These come from the Thuto Flow server's tools. Claude will tell you when you hit one.

- Nothing can be deleted: courses, lessons, categories and document types have to be removed in the
  Thuto Flow admin.
- Categories and document types can't be renamed.
- A course's billing (per lesson or per course) can't be changed once it has been created.
- Enrolment details beyond what the dashboard shows, such as individual student records, aren't
  available.

## Installing

Add the plugin to Claude from the marketplace or repository it is published in. To try it locally with
Claude Code:

```bash
claude --plugin-dir /path/to/thutoflow-claude-plugin
```

The first time, sign in to Thuto Flow when Claude asks (in Claude Code, run `/mcp`, pick `thutoflow`
and authenticate). After that the Thuto Flow tools and skills are ready to use.

## Layout

```
.claude-plugin/plugin.json          Plugin manifest
.mcp.json                           Thuto Flow MCP server (https://mcp.thutoflow.com/mcp)
skills/
  create-course/SKILL.md
  edit-course/SKILL.md
  manage-lessons/SKILL.md
  manage-categories-and-documents/SKILL.md
  review-dashboard/SKILL.md
  review-finances/
    SKILL.md
    scripts/finance_report.py       Builds the finance PDF from the server's data
```

## Author

[Patrice Chaula](https://patricechaula.co.za) · [thutoflow.com](https://thutoflow.com)
