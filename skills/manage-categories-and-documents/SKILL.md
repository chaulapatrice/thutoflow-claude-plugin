---
name: manage-categories-and-documents
description: Organise Thuto Flow course categories and the document types students upload (ID copy, proof of residence, medical report), and attach them to courses. Use when the user asks to list, add or tidy categories or required documents, or to change which categories or documents a course uses on Thuto Flow.
---

# Manage categories and required documents

Categories group courses in listings. Document types are the uploads a course can ask students for
(e.g. "Certified ID copy", "Proof of residence", "Medical Report"). Both are shared across courses, so
reuse matters more than creation: a near-duplicate splits courses across two categories or makes
students upload the same document twice.

Tools: `list_categories`, `create_category`, `list_documents`, `create_document`, and `get_course` /
`edit_course` to attach them to a course. Creating needs an administrator.

## Listing

- `list_categories` and `list_documents` take an optional `search` (name contains). Search with a key
  word, not the full name: "truck", not "Heavy Truck Licences".
- Show results as a short list of names (with ids only if the user will need them).

## Creating

1. **Search first** with two or three key words and likely synonyms ("ID", "identity"; "residence",
   "address"; "IT", "cloud", "computing").
2. If something close exists, propose reusing it and say why. Only create when nothing fits.
3. Names are unique regardless of case, so a create with the same name as an existing one fails.
4. Naming:
   - Categories: a broad subject in title case, plural where natural: "Heavy Machinery",
     "Cloud Computing", "Languages". Broad enough to hold several courses; not one course per category.
   - Documents: what the student uploads, specific about form where it matters:
     "Certified ID copy", "Proof of residence (not older than 3 months)", "Curriculum Vitae (CV)".
5. Tell the user what you created. There is no tool to rename or delete a category or document type;
   mistakes must be fixed in the Thuto Flow admin, which is another reason to confirm the name first.

## Attaching to a course

1. Read the course with `get_course` to see its current categories and documents.
2. `edit_course` **replaces the whole list** for `categories` and `documents_required`. Send the full
   new list: current items plus additions, minus removals.
3. A course needs at least one category.
4. For each document decide `is_mandatory`: mandatory only when the course cannot start without it (e.g. a
   medical report for a heavy-vehicle licence); otherwise optional.
5. Confirm the before → after with the user, apply, then verify with `get_course`.

## Tidying up

When asked to tidy categories or documents, list them, point out likely duplicates or near-duplicates
and empty-looking groupings, and propose which to keep. Moving courses onto the kept item is done
course by course with `edit_course`; removing the unused item has to be done in the Thuto Flow admin.
