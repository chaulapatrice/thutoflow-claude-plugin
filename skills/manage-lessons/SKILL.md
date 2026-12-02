---
name: manage-lessons
description: Add, write, edit and reorder the lessons of a Thuto Flow course with the Thuto Flow tools, including lesson HTML content and diagrams. Use when the user asks to add lessons, write or outline a course's lessons, fix or rewrite a lesson, change a lesson's length, or change the lesson order on Thuto Flow.
---

# Manage a course's lessons

Lessons are managed with `add_lesson`, `edit_lesson` and `reorder_lessons`. Only administrators can use
them. Students already enrolled (and paid) see every change at once: new lessons are added to their
course and a new order is applied to their lessons too.

## Workflow

1. **Find the course.** Use the slug the user gave, or call `list_courses` and match by name. Ask if more
   than one course could be meant.
2. **Read the lessons** with `get_course`. Note each lesson's id, title, duration and position.
3. **Plan.** Agree the list of changes with the user before writing anything:
   - lessons to add (title, length, full or outline),
   - lessons to edit (id, which fields),
   - the new order, if it changes.
   If the course has enrolled students, say that they will see the changes immediately.
4. **Write the content** (rules below). For long courses, write and confirm a few lessons at a time
   rather than all at once.
5. **Apply.**
   - New lessons: `add_lesson` once per lesson, **in course order**. Lessons are always appended to the
     end, so add them in the order students should take them.
   - Changes: `edit_lesson` with the lesson id and only the fields that change.
   - Order: `reorder_lessons` with **every** lesson id of the course, each exactly once. Call
     `get_course` first so lessons added in this session are included.
6. **Verify** with `get_course` and check titles, numbering and order.

## Avoiding mistakes

- **No duplicates.** Before adding, compare against the existing titles. If an add fails part-way
  through a batch, re-read the course before retrying so nothing is added twice.
- **No delete tool.** A lesson cannot be removed with these tools. To retire one, ask the user: either
  rewrite it into something useful with `edit_lesson`, or remove it in the Thuto Flow admin.
- **Numbering.** Titles are "Lesson N: Topic". After inserting or reordering, titles with numbers can be
  wrong: renumber them with `edit_lesson` (title only) so the numbers match the new order.
- **Course duration.** The course's total `duration` is not updated automatically. If the lessons now
  add up to a clearly different length, tell the user and offer to update it with the `edit-course` skill.

## Field rules

- `title`: "Lesson N: Topic", e.g. "Lesson 3: Reversing and parking". At most 255 characters.
- `duration`: the lesson's length in seconds (30 minutes = 1800, 60 minutes = 3600, 90 minutes = 5400).
- `description`: the lesson content as HTML, shown to enrolled students.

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

An **outline** lesson (planned but not yet written in full) is the first line plus a bullet list of what
it will cover. Tell the user clearly which lessons are full and which are outlines. Turning an outline
into a full lesson later is an `edit_lesson` on its description.

Writing:

- Plain words, South African English (licence, programme, practise as a verb).
- Short paragraphs, one idea each. Steps as numbered lists.
- Facts only from the user or well-established knowledge of the subject. No invented statistics,
  regulations, exam questions or instructor names.
- The time stated in the first line matches `duration`.

Diagrams: inline `svg` with a `viewBox`, `width="100%"`, `role="img"` and an `aria-label`, text of at
least 11px, and the course's colours. Draw only facts stated in the lesson.

Content that needs an expert check before students see it (languages other than English, legal or
safety rules, exam facts that change): write it, then tell the user it needs review by a qualified person.

## After changing

Report in a few lines: the course, the lessons added (full or outline), edited and moved, the final order,
and anything still to do (outlines to finish, content to review, course duration to update).
