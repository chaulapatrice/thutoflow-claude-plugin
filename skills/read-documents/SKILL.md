---
name: read-documents
description: List and search the Thuto Flow document types students can be asked to upload (ID copy, proof of residence, medical report) with the Thuto Flow tools, and point out duplicates. Use when the user asks what document types exist, looks for one, or wants them reviewed or tidied on Thuto Flow.
---

# Read document types

Document types are read with `list_documents` (newest first). This skill only reads: it changes nothing.

## Workflow

1. Call `list_documents`. To look for one, pass `search` with a key word ("ID", "residence", "medical")
   and try a synonym if nothing comes back.
2. Show the names as a short list, with ids only when the user will need them (e.g. for a course update).
3. To see which documents a particular course requires, and whether each is mandatory, read the course
   with `get_course`.
4. For a review, add the checks below.

## Checks

- **Duplicates and near-duplicates:** the same document under different names ("ID copy" and "Certified
  ID copy"), spelling variants.
- **Vague names:** "Document", "Proof" with no detail of what to upload.

Propose which to keep. Switching courses to the kept document is done course by course with the
`update-course` skill. Renaming or removing a document type has no tool: tell the user to do it in the
Thuto Flow admin.

New document types: use the `create-document` skill.
