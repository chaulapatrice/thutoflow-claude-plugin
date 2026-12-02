---
name: create-document
description: Create a new Thuto Flow document type (a document students upload, such as a certified ID copy, proof of residence or medical report) with the Thuto Flow tools, after checking no existing one fits. Use when the user asks to add a required document type on Thuto Flow, or when a course needs a document that doesn't exist yet.
---

# Create a document type

Document types are the uploads a course can ask students for. They are shared by every course, so reuse
comes before creation: a near-duplicate makes students upload the same thing twice. They are created with
`create_document`; only administrators can create them.

## Workflow

1. **Search first** with `list_documents`, using `search` with key words and synonyms ("ID",
   "identity"; "residence", "address"; "CV", "curriculum").
2. **If something close exists**, propose reusing it and say why. Create only when nothing fits.
3. **Name it** (rules below) and confirm the exact name with the user. There is no tool to rename or
   delete a document type, so a wrong name has to be fixed in the Thuto Flow admin.
4. **Create** with `create_document`.
5. Report the name and id. To require it on a course, use the `update-course` skill (or `create-course`
   for a new course), where it is set as mandatory or optional.

## Naming

- Say what the student uploads, specific about form where it matters: "Certified ID copy",
  "Proof of residence (not older than 3 months)", "Curriculum Vitae (CV)", "Medical Report".
- Unique regardless of case: a create with an existing name fails.
- At most 255 characters.
