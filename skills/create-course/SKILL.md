---
name: create-course
description: Create a new Thuto Flow course with the Thuto Flow tools, from course details to categories, required documents, price, duration and optional lessons. Use when the user asks to create, add, set up or list a new course on Thuto Flow.
---

# Create a Thuto Flow course

Courses are created with the Thuto Flow MCP tools. Only administrators can create them, and a new course
is visible to students as soon as it is created, so the details are confirmed with the user before anything is written.

## Workflow

1. **Gather the details.** Use what the user already gave; ask in one message only for what is missing
   and cannot be reasonably inferred:
   - name
   - who it is for and what they will be able to do afterwards (for the description)
   - price in rand, and whether it is billed per course or per lesson
   - total duration and the unit to show it in
   - category
   - documents students must or may upload
   - image URL (optional)
2. **Check it doesn't already exist.** Call `list_courses` and compare names. If a similar course exists
   (same subject, e.g. two AWS Cloud Practitioner courses), stop and ask whether to edit that one with
   `edit_course` instead. Duplicates confuse students and split enrolments.
3. **Resolve categories.** Call `list_categories` (use `search` with a key word). Reuse a matching
   category. Only call `create_category` when nothing fits, and say you are creating it. Names are
   unique regardless of case.
4. **Resolve required documents.** Call `list_documents` and reuse existing types (e.g. "Medical Report",
   "Curriculum Vitae (CV)"). Only call `create_document` for a genuinely new type. Decide `is_mandatory`
   per document: mandatory only when the course cannot start without it (e.g. a medical report for a
   heavy-vehicle licence).
5. **Write the description** (rules below).
6. **Work out the duration in seconds** (table below).
7. **Confirm.** Show the user a short summary: name, price and billing, duration, categories,
   documents (mandatory or optional), image, and the description. Wait for a yes.
8. **Create it** with `create_course`.
9. **Verify** with `get_course` using the returned slug, then give the user the course name, slug and
   price as stored. Offer to add lessons.

## Field rules

### Duration

`duration` is the **total length in seconds**. `duration_unit` is only how it is displayed.

| Unit | Seconds per unit | Example |
| --- | --- | --- |
| `MINUTES` | 60 | 45 minutes = 2700 |
| `HOURS` | 3600 | 10 hours = 36000 |
| `DAYS` | 86400 | 5 days = 432000 |
| `WEEKS` | 604800 | 4 weeks = 2419200 |

- Pick the unit students think in: practical programmes in `DAYS`, online courses in `WEEKS`.
- The duration must match the description. A "5-day programme" is `432000` with `DAYS`, never
  `604800` with `WEEKS`.

### Price and billing

- `price` is in rand (ZAR), as a number, e.g. `4500` or `"4500.00"`.
- `bill_by_lesson: false` (default): the price is for the whole course.
- `bill_by_lesson: true`: the price is **per lesson**. Use this only when students pay lesson by lesson
  (e.g. live language lessons). It cannot be changed later with `edit_course`, so confirm it.
- Never invent a price. If the user gives none, ask.

### Description

The description is the course's sales text on the website and in listings.

- 2 to 4 sentences, under about 70 words.
- First sentence: the outcome. What the student can do or get after the course.
- Then how it is delivered (online theory through Thuto Flow, practical yard or site training,
  workshops) and who it is for.
- Plain words, South African English (licence, programme, practise as a verb).
- Facts only from the user. No invented pass rates, accreditations, instructor names or job guarantees.
- Plain text, no HTML.

Example: "Get your Code 14 (EC) licence with structured training on real trucks. Theory online through
Thuto Flow, practical yard and road training with qualified instructors, and full preparation for your
K53 test."

### Name

- Clear and searchable first, then the benefit: "SQL for Data Analysts",
  "Code 14 (EC) Licence Training: Pass Your Heavy Truck Test".
- Single spaces only, no trailing punctuation, at most 255 characters.

### Image

- `display_image_url` must be a public HTTPS image, ideally hosted on `api.thutoflow.com`.
- Leave it out rather than use a placeholder or a link that will expire (for example a temporary
  download link from a design tool).

## Adding lessons (when the user asks)

Use `add_lesson` once per lesson, in order. Lessons are appended to the end of the course.

- `title`: "Lesson N: Topic", e.g. "Lesson 3: AWS Global Infrastructure".
- `duration`: the lesson's length in seconds (60 minutes = 3600).
- `description`: the lesson content as HTML, shown to enrolled students.
- Students already enrolled get every new lesson immediately. On a course with enrolments, tell the
  user before adding lessons.
- Before adding, call `get_course` and check which lessons already exist, so nothing is added twice.
- To fix a lesson use `edit_lesson`; to change the order use `reorder_lessons` with every lesson id
  exactly once.

### Lesson HTML

Use only these tags: `p`, `h3`, `ul`, `ol`, `li`, `strong`, `em`, and inline `svg` for diagrams.
No scripts, iframes, inline styles on text, or external images.

A full lesson follows this structure:

```html
<p><strong>Week 1 · Topic area</strong> · 60 minutes</p>
<p>One short paragraph: why this lesson matters and what the student will be able to do.</p>
<h3>What you will learn</h3>
<ul><li>…</li></ul>
<h3>1. First section</h3>
<p>…</p>
<!-- optional inline SVG diagram -->
<h3>Lab / Practical</h3>
<ol><li>…</li></ol>
<h3>Key terms</h3>
<ul><li><strong>Term:</strong> plain definition.</li></ul>
<h3>Tips</h3>
<ul><li>…</li></ul>
```

An outline lesson (planned but not yet written in full) is the first line plus a bullet list of what it
will cover. Say clearly to the user which lessons are full and which are outlines.

Diagrams: inline `svg` with a `viewBox`, `width="100%"`, a `role="img"` and an `aria-label`, readable
text of at least 11px, and the course's colours. Draw only facts stated in the lesson.

Content that needs an expert check before students see it (languages other than English, legal or safety
rules, exam facts that change): write it, then tell the user it needs review by a qualified person.

## After creating

Report in a few lines: the course name and slug, price and billing, duration, categories, documents,
and the number of lessons added. Point out anything you left out or that still needs a decision
(image, lessons, review).