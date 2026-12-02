---
name: reorder-lessons
description: Change the order of a Thuto Flow course's lessons with the Thuto Flow tools, then renumber lesson titles to match. Use when the user asks to move, reorder, swap or resequence lessons, or to put a lesson first, last or after another one on Thuto Flow.
---

# Reorder lessons

The order is changed with `reorder_lessons`, which takes **every** lesson id of the course, each exactly
once, in the new order. Only administrators can use it. Enrolled students' lessons are reordered to
match, so the change is confirmed first.

## Workflow

1. **Find the course.** Use the slug the user gave, or call `list_courses` and match by name. Ask if more
   than one course could be meant.
2. **Read the current order** with `get_course`: each lesson's id, title and position. Use this fresh
   read, so lessons added since an earlier read are included.
3. **Work out the new order** from the request ("move the safety lesson to the start", "swap 3 and 4").
   If a lesson the user names could match more than one, ask which.
4. **Confirm.** Show the new order as a numbered list of titles, marking the lessons that move.
   If the course has enrolled students, say their lessons will be reordered too.
5. **Apply** with `reorder_lessons`: the course slug and the full list of ids in the new order. It
   returns the lessons in their new order: check it matches.
6**Verify** with `get_course`.

## Rules

- **Every id, once.** Leaving a lesson out or repeating one is rejected. Count the ids against the
  course's lessons before calling.
- **Only the order changes.** Content and lengths are untouched, apart from the renumbered titles. For
  other changes, use the `update-lesson` skill.
- **Content that refers to order.** If a lesson's text says "in the previous lesson" or "Week 2", point
  out the lessons whose wording may no longer fit, and offer to fix them with `update-lesson`.

## After reordering

Report the final order as a numbered list of titles, the titles renumbered, and any lesson whose wording
may need an update.
