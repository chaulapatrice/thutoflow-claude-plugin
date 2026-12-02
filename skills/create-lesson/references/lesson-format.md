# Lesson format

Shared by the `create-lesson` and `update-lesson` skills.

## Fields

- `title`: "Topic", e.g. "Reversing and parking". At most 255 characters.
- `duration`: the lesson's length in seconds (30 minutes = 1800, 60 minutes = 3600, 90 minutes = 5400).
- `description`: the lesson content as HTML, shown to enrolled students.

## HTML

Use only these tags: `p`, `h3`, `ul`, `ol`, `li`, `strong`, `em`, and inline `svg` for diagrams.
No scripts, iframes, inline styles on text, or external images.

### Full lesson

```html
<p><strong>Week 1 · Topic area</strong> · 60 minutes</p>
<p>One short paragraph: why this lesson matters and what the student will be able to do.</p>
<h3>What you will learn</h3>
<ul><li>…</li></ul>
<h3>1. First section</h3>
<p>…</p>
<!-- optional inline SVG diagram -->
<h3>Lab / Practical</h3>
<ol><li>…</li></ol>
<h3>Key terms</h3>
<ul><li><strong>Term:</strong> plain definition.</li></ul>
<h3>Tips</h3>
<ul><li>…</li></ul>
```

### Outline lesson

A lesson planned but not yet written in full: the first line plus a bullet list of what it will cover.

```html
<p><strong>Week 2 · Topic area</strong> · 60 minutes</p>
<ul><li>…</li><li>…</li></ul>
```

Always tell the user which lessons are full and which are outlines.

## Writing

- Plain words, South African English (licence, programme, practise as a verb).
- Short paragraphs, one idea each. Steps as numbered lists.
- Facts only from the user or well-established knowledge of the subject. No invented statistics,
  regulations, exam questions or instructor names.
- The time stated in the first line matches `duration`.

## Diagrams

Inline `svg` with a `viewBox`, `width="100%"`, `role="img"` and an `aria-label`, text of at least 11px,
and the course's colours. Draw only facts stated in the lesson.

## Expert review

Content that needs an expert check before students see it (languages other than English, legal or safety
rules, exam facts that change): write it, then tell the user it needs review by a qualified person.
