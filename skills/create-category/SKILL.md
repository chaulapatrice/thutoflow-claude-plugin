---
name: create-category
description: Create a new Thuto Flow course category with the Thuto Flow tools, after checking no existing category fits. Use when the user asks to add or create a course category on Thuto Flow, or when a new course needs a category that doesn't exist yet.
---

# Create a category

Categories group courses in listings and are shared by every course, so reuse comes before creation: a
near-duplicate ("IT" next to "Information Technology") splits courses that belong together. Categories are
created with `create_category`; only administrators can create them.

## Workflow

1. **Search first** with `list_categories`, using `search` with two or three key words and likely
   synonyms ("IT", "computing", "cloud"; "truck", "heavy", "vehicle").
2. **If something close exists**, propose reusing it and say why. Create only when nothing fits.
3. **Name it** (rules below) and confirm the exact name with the user. There is no tool to rename or delete
   a category, so a wrong name has to be fixed in the Thuto Flow admin.
4. **Create** with `create_category`. The slug is generated from the name.
5. Report the name and id. To put a course in it, use the `update-course` skill (or `create-course` for a
   new course).

## Naming

- A broad subject in title case, plural where natural: "Heavy Machinery", "Cloud Computing", "Languages".
- Broad enough to hold several courses. Not one category per course.
- Unique regardless of case: a create with an existing name fails.
- At most 255 characters, no trailing punctuation.
