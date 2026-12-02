---
name: update-course
description: Change an existing Thuto Flow course with the Thuto Flow tools (its name, description, price, duration, categories, required documents or image). Use when the user asks to edit, update, rename, reprice, recategorise or fix a course on Thuto Flow.
---

# Edit a Thuto Flow course

Courses are changed with `edit_course`. Only administrators can edit them, and every change is live for
students straight away, so the change is shown to the user and confirmed before it is written.

## Workflow

1. **Find the course.** If the user gave no slug, call `list_courses` and match by name. If more than one
   course could be meant, ask which one. Never guess between two courses.
2. **Read its current state** with `get_course`. Every change is planned against what is stored, not
   against what the user remembers.
3. **Work out the change.** Only the fields that change are sent; leave the rest out.
   - Lists replace, they do not add. `categories` and `documents_required` replace the **whole** list
     when given. To add or remove one item, send the current list with that item added or removed.
   - New categories or documents: find them with the `read-categories` / `read-documents` skills and
     create only when nothing fits (`create-category` / `create-document`).
4. **Confirm.** Show a before → after for each field that changes, and the consequences (below).
   Wait for a yes.
5. **Apply** with `edit_course` (slug + `changes`).
6. **Verify** with `get_course` and report what is now stored.

## Field rules

The rules for name, description, duration, price and image are the same as when creating a course
(see the `create-course` skill). In short:

- `duration` is the total in seconds; `duration_unit` is only how it is shown (`MINUTES` 60,
  `HOURS` 3600, `DAYS` 86400, `WEEKS` 604800). If the description states a length, keep the two in step:
  changing one usually means changing the other.
- `price` is in rand. Never invent one.
- Description: 2 to 4 sentences, outcome first, facts only from the user, plain text, South African English.
- `display_image_url`: a public HTTPS image, never a placeholder or an expiring link.

## Things to tell the user before changing

- **Price.** The old price is kept in the course's price history. The tools do not show whether existing
  enrolments keep the price they signed up at; if the user asks, say you cannot confirm it.
- **Billing per lesson vs per course** (`bill_by_lesson`) **cannot be changed** with these tools. If the
  user wants to switch, say so; the options are to ask Thuto Flow support or to create a new course with
  the right billing (`create-course`) and stop selling the old one.
- **Name.** Changing the name may not change the slug. Use the slug `get_course` returns afterwards, and
  warn that links shared earlier may still use the old one.
- **Required documents.** Making a document mandatory affects students who have not uploaded it yet.
- **Categories.** At least one category must remain.

## What this skill does not do

- Lessons: use the `create-lesson`, `read-lessons`, `update-lesson` or `reorder-lessons` skill.
- Deleting or hiding a course: there is no tool for it. Tell the user to do it in the Thuto Flow admin.

## After editing

Report in a few lines: the course name and slug, each field changed (old → new), and anything still
open (for example a description that no longer matches the new duration).
