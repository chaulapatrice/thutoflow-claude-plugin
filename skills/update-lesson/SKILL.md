---
name: update-lesson
description: Change an existing lesson of a Thuto Flow course with the Thuto Flow tools (rewrite its content, finish an outline, fix its title or length). Use when the user asks to edit, rewrite, fix, expand, rename or shorten a lesson on Thuto Flow. To change the order of lessons, use reorder-lessons instead.
---

# Update a lesson

A lesson is changed with `edit_lesson`: its title, content (description) or length. Only administrators
can edit lessons. Enrolled students see the change at once. To move a lesson, use the `reorder-lessons`
skill.

## Workflow

1. **Find the course.** Use the slug the user gave, or call `list_courses` and match by name. Ask if more
   than one course could be meant.
2. **Find the lesson** with `get_course`: its id, title, length and content. If the user's description
   could match more than one lesson, ask which.
3. **Plan the change** and confirm with the user: each field that changes, old → new (for content, a
   summary of what changes).
4. **Write new content** following the lesson format in the `create-lesson` skill
   ([../create-lesson/references/lesson-format.md](../create-lesson/references/lesson-format.md)).
5. **Apply** with `edit_lesson`: the course slug, the lesson id and only the fields that change.
6. **Verify** with `get_course`.

When several lessons change, confirm the whole plan once, then repeat steps 4 to 6 for each.

## Rules

- **Change only what was asked.** Rewriting a lesson keeps its title and length unless they are part of
  the request.
- **Finishing an outline** means writing the full lesson: keep the topics the outline promised.
- **Length.** When content grows or shrinks a lot, update `duration` and the time in the first line
  together. If the lessons no longer add up to the course's total duration, offer to fix it with the
  `update-course` skill.
- **Title numbers.** Keep "Lesson N" matching the lesson's position. Renumbering after a move is done
  by the `reorder-lessons` skill.
- **No deleting.** There is no tool to remove a lesson. Offer to rewrite it into something useful, or
  tell the user to remove it in the Thuto Flow admin.

## After updating

Report in a few lines: the lesson(s) changed, what changed in each, and anything still to do (outlines
left, content to review, course duration).
