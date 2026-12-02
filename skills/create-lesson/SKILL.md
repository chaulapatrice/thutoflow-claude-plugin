---
name: create-lesson
description: Add a new lesson to an existing Thuto Flow course with the Thuto Flow tools, writing its content in full or as an outline. Use when the user asks to add, write, plan or outline a lesson (or several) for a course on Thuto Flow.
---

# Create a lesson

A lesson is added with `add_lesson`. Only administrators can add lessons. A new lesson always goes to
the **end** of the course, and students already enrolled (and paid) get it immediately.

## Workflow

1. **Find the course.** Use the slug the user gave, or call `list_courses` and match by name. Ask if more
   than one course could be meant.
2. **Read what is there** with `get_course`: the existing lessons' titles, order and lengths, so the
   lesson isn't a duplicate and its number follows on.
3. **Plan the lesson** with the user: title, length, and whether it is written in full or as an outline.
   If the course has enrolled students, say they will see it straight away.
4. **Write the content** following [references/lesson-format.md](references/lesson-format.md).
5. **Confirm**, then add it with `add_lesson`.
6. **Verify** with `get_course`.

## Several lessons

When the user asks for several, plan them all first, then repeat steps 4 to 6 for each, **in the order
students should take them**, since each one lands at the end. For a long series, write and confirm a few
at a time rather than all at once. If an add fails part-way, re-read the course before retrying so
nothing is added twice.

## Rules

- **No duplicates.** Compare the title and topic against the existing lessons first.
- **Numbering follows on.** If the course has 4 lessons, the new one is "Lesson 5: …".
- **Not at the end?** Add it, then move it with the `reorder-lessons` skill, which also renumbers titles.
- **Course duration.** The course's total `duration` does not change when a lesson is added. If the
  lessons now clearly add up to more, tell the user and offer to update it with the `update-course` skill.

## After creating

Report in a few lines: the course, the lesson(s) added with their length, which are full and which are
outlines, and anything still to do (outlines to finish, content to review, order, course duration).
