# Populating the schema for a new subject

A step-by-step workflow, written so that a person or Claude can follow it in order. Each step ends
with `python3 tools/validate.py` passing.

## 0. Start a new site

Use this repository as a template (GitHub → *Use this template*), or fork it, or keep several subjects
side by side:

```bash
cp -r content my-subject            # start from the example …
rm -r my-subject/10-courses/* my-subject/20-exams/* my-subject/30-concepts/* my-subject/50-theorems my-subject/60-sources/*
python3 tools/build_site.py my-subject --out my-subject-site
```

Edit `site.json`: `id`, `title`, `shortTitle`, `tagline`, `lang`, `locale`, `strings`, `repo`,
`periodsPerGroup` (2 = years of two semesters), `disclaimer`, `license`, `types`.

## 1. Gather the official skeleton (do not write notes yet)

Collect, and keep links to:

- the **curriculum / study plan**: courses, periods, credits;
- each course's **syllabus** (list of lesson topics), and reading list;
- **exam syllabi** that span several courses, if any.

Ask the owner for the documents if they are not public. Record where each came from in the program
page and in the course pages (e.g. `syllabus: https://…` in front matter).

## 2. Program and courses

- One `program` node (`00-program/<id>.md`): what the program is, its structure, links to the official documents.
- One `course` node per course: `periods`, `credits`, `short`, and `prerequisites` (only those the
  curriculum states or that are clearly necessary; say in the body which are editorial).

```bash
python3 tools/new_node.py course logic "Foundations of Logic" --periods 1
```

Check on the course map (`#map`) that periods and arrows look right.

## 3. Lessons as skeletons

One `lesson` per syllabus item, id `PREFIX-NNN` with zero-padded numbers so files sort, `parent:` the
course, `status: skeleton`, body = the exact syllabus wording in a `> ` quote. Add `section:` when the
syllabus has parts. Exam questions are lessons with `parent: <exam>` and `courses: [...]`.

Do this for the whole syllabus before writing any notes: the site then shows what is missing.

## 4. Sources

One `source` per reading-list item: `author`, `title`, `publisher`, `kind`. Fill `year`, `edition`,
`isbn` only from the document itself or a library record you can link. Link lessons to sources in their
`## Sources` section; give chapters or pages only when they were checked in that edition.

## 5. Write lessons (draft) and extract concepts

For each lesson, in syllabus order:

1. Read the syllabus item and the sources available.
2. List the key terms. For each, find an existing concept (`30-concepts/`, search `aka` too) or create one
   with a one- or two-sentence definition.
3. Write the lesson by section (definition and place → elements → disputes/practice → sources),
   linking concepts with `[[id]]` instead of redefining them.
4. Add 2–8 flashcards in `## Flashcards` (`front :: back`), one fact each.
5. Set `status: draft`, `depth:` to the level reached. Leave `last-verified` empty.

Work in batches of 5–10 lessons, then validate, build, and look at the course network
(`#network-<course>`): lessons that share concepts should now be connected.

## 6. Verification (human)

A person checks the lesson against the current sources, fixes it, and sets `status: verified` and
`last-verified: YYYY-MM-DD`. Claude can prepare a checklist of claims to verify, but must not mark
pages verified on its own.

## 7. Publish

```bash
python3 tools/validate.py && python3 tools/build_site.py
git add content docs && git commit -m "Add lessons LOG-001…LOG-010"
```

GitHub Pages serves `docs/`. Readers can rate pages and propose edits through GitHub issues and
pull requests; when the page runs as a claude.ai artifact, suggestions are stored for owner review.

## Prompts that work well with Claude

- "Read `CLAUDE.md` and `guide/SCHEMA.md`. Here is the curriculum PDF: create the program and course nodes."
- "Create skeleton lessons for course `logic` from this syllabus, ids `LOG-001`…, exact wording."
- "Write lessons LOG-001 to LOG-005 as drafts. Reuse existing concepts; create missing ones. No page numbers."
- "Validate and build, then list the warnings you could not fix and why."
- "Translate `tools/i18n/en.json` into Polish as `pl.json`, keep the keys."
