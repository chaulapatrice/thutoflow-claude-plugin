---
name: read-lessons
description: Show the lessons of a Thuto Flow course with the Thuto Flow tools (their order, titles, lengths and content) and check them for gaps such as outlines not yet written, numbering out of step or a total that no longer matches the course duration. Use when the user asks what lessons a course has, to see or review a lesson, or how far a course's content is written on Thuto Flow.
---

# Read lessons

Lessons are read with `get_course`, which returns the course with its lessons in order. This skill only
reads: it changes nothing.

## Workflow

1. **Find the course.** Use the slug the user gave, or call `list_courses` and match by name. Ask if more
   than one course could be meant.
2. Call `get_course`.
3. Answer what the user asked:
   - **The list:** a table of position, title, length (in minutes or hours) and status (full or outline).
     Include lesson ids only when the user will need them, e.g. before an update.
   - **One lesson:** its title, length and content, with the HTML turned into readable text (headings,
     lists). Don't dump raw HTML unless asked.
   - **A review:** the list plus the checks below.

## Checks

- **Full or outline.** A lesson is an outline when its content is only the first line and a bullet list,
  with no sections (see the format in the `create-lesson` skill). Count how many are still outlines.
- **Numbering.** Titles numbered "Lesson N" should match their position. List any that don't.
- **Duplicates.** Two lessons on the same topic.
- **Length.** The sum of the lesson lengths against the course's `duration`. Point out a clear mismatch
  (lessons adding up to 3 hours on a "40-hour course"). On practical courses the lessons may cover only
  the theory, so ask before calling it an error.
- **Stated time.** The time in a lesson's first line against its `duration`.

## After reading

Keep it short. End with what could be done next, if anything stands out: write outlines in full or fix
a lesson (`update-lesson`), reorder and renumber (`reorder-lessons`), add missing lessons
(`create-lesson`), or fix the course duration (`update-course`).
