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
  | Finance report | Administrator (their company) or SuperAdministrator (all companies) |

- **For the finance PDF only:** Python 3 and the `reportlab` library (`pip install reportlab`). Claude
  installs it when it is missing.

## Skills

Skills follow a **create, read, update** pattern: one skill per action on each thing Thuto Flow manages.
Read skills never change anything. There are no delete skills, because the server has no delete tools
(see [Limits](#limits)).

| | Create | Read | Update |
| --- | --- | --- | --- |
| **Courses** | `create-course` | | `update-course` |
| **Lessons** | `create-lesson` | `read-lessons` | `update-lesson`, `reorder-lessons` |
| **Categories** | `create-category` | `read-categories` | via `update-course` |
| **Document types** | `create-document` | `read-documents` | via `update-course` |

Categories and document types can't be changed themselves; what changes is which ones a course uses, and
that is a course update.

### Courses

| Skill | What it does | Try saying |
| --- | --- | --- |
| `create-course` | Creates a course: details, price and billing, duration, categories, required documents and description. Checks for duplicates first and confirms before creating. | "Create a 5-day Code 10 licence course for R 6 500" |
| `update-course` | Changes a course's name, description, price, duration, categories, required documents (mandatory or optional) or image, showing a before → after first. | "Raise the AWS Cloud Practitioner price to R 3 000" |

### Lessons

| Skill | What it does | Try saying |
| --- | --- | --- |
| `create-lesson` | Plans, writes (in full or as an outline) and adds a new lesson to a course; several in a row when asked. | "Add six lessons to the SQL course, outlines for now" |
| `read-lessons` | Shows a course's lessons or one lesson's content, and checks for unwritten outlines, numbering out of step and lengths that don't add up. | "Which Code 14 lessons are still outlines?" |
| `update-lesson` | Rewrites a lesson, finishes an outline, or fixes its title or length. | "Write lesson 3 of the SQL course in full" |
| `reorder-lessons` | Changes the order of a course's lessons. | "Move the safety lesson to the start" |

### Categories and document types

| Skill | What it does | Try saying |
| --- | --- | --- |
| `create-category` | Creates a course category after checking nothing similar exists. | "Add a Languages category" |
| `read-categories` | Lists and searches categories and points out duplicates. | "Which categories do we have?" |
| `create-document` | Creates a document type students upload (e.g. certified ID copy) after checking nothing similar exists. | "Add a driver's licence copy document" |
| `read-documents` | Lists and searches document types and points out duplicates. | "Do we have a proof of residence document?" |

### Reports

| Skill | What it does | Try saying |
| --- | --- | --- |
| `review-dashboard` | Summarises your dashboard and points out what needs attention: enrolments, revenue, balances owed, instructor workload, upcoming lessons, student progress. | "How are enrolments looking this month?" |
| `review-finances` | Builds a one-page PDF finance report for the last six months (your company's, or the whole platform's for a SuperAdministrator): paid and pending per month with a chart, earnings per course, and points that need attention. | "Give me a finance report" |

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
  update-course/SKILL.md
  create-lesson/
    SKILL.md
    references/lesson-format.md     Lesson HTML format, shared with update-lesson
  read-lessons/SKILL.md
  update-lesson/SKILL.md
  reorder-lessons/SKILL.md
  create-category/SKILL.md
  read-categories/SKILL.md
  create-document/SKILL.md
  read-documents/SKILL.md
  review-dashboard/SKILL.md
  review-finances/
    SKILL.md
    scripts/finance_report.py       Builds the finance PDF from the server's data
```

## Author

[Patrice Chaula](https://patricechaula.co.za) · [thutoflow.com](https://thutoflow.com)
