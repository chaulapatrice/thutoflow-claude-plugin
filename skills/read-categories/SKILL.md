---
name: read-categories
description: List and search Thuto Flow course categories with the Thuto Flow tools, and point out duplicates or near-duplicates. Use when the user asks what categories exist, looks for a category, or wants the categories reviewed or tidied on Thuto Flow.
---

# Read categories

Categories are read with `list_categories`. This skill only reads: it changes nothing.

## Workflow

1. Call `list_categories`. To look for one, pass `search` with a key word, not the full name: "truck",
   not "Heavy Truck Licences". Try a synonym if nothing comes back.
2. Show the names as a short list, with ids only when the user will need them (e.g. for a course update).
3. For a review, add the checks below.

## Checks

- **Duplicates and near-duplicates:** same subject under different names ("IT" and "Information
  Technology"), singular and plural, spelling variants.
- **Too narrow:** a category that reads like a single course name.

Propose which to keep. Moving courses onto the kept category is done course by course with the
`update-course` skill. Renaming or removing a category has no tool: tell the user to do it in the Thuto
Flow admin.

New categories: use the `create-category` skill.
