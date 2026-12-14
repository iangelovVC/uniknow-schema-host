# uniknow-schema-host

**A template for turning a university program into a navigable knowledge schema.**
Write notes as plain Markdown files – program → courses → lessons → shared concepts → sources – and
get one self-contained web page with a course tree, breadcrumbs, course map with prerequisite chains,
link network, backlinks, concept and source indexes, flashcards with spaced repetition, a speed
reader, video lists, bookmarks, reading settings and a feedback/suggested-edit bar.

No server, no framework, no dependencies: Python 3 builds it, any static host serves it, and it opens
straight from disk. The same folder works as an Obsidian or Logseq vault.

It was extracted from a study site for a law degree and is meant to be reused for **any subject** –
especially by Claude, which can populate it from a curriculum and syllabi (see [`CLAUDE.md`](CLAUDE.md)).

## Quick start

```bash
git clone https://github.com/iangelovVC/uniknow-schema-host
cd uniknow-schema-host
python3 tools/validate.py          # check the content
python3 tools/build_site.py        # build docs/index.html
open docs/index.html               # or: xdg-open / start
```

The repository ships with a tiny example program (three courses, an exam, a few lessons and
concepts) in [`content/`](content/). Replace it with your own subject.

## How it works

```
content/            your knowledge: Markdown + YAML front matter, one file per node
  site.json         title, language, periods, node types, features
tools/
  build_site.py     content/ → docs/index.html (+ docs/anki.txt, content/INDEX.md)
  validate.py       checks ids, parents, links, statuses, flashcards
  new_node.py       creates a node from templates/<type>.md in the right folder
  site_template.html  the engine: one HTML file with inline CSS and JS
  i18n/             UI strings (en, bg) – add your language
templates/          starting points for each node type
guide/              SCHEMA.md (data format), POPULATING.md (workflow)
docs/               build output, served by GitHub Pages
```

A lesson file looks like this:

```markdown
---
id: LOG-001
type: lesson
title: "Propositions and logical connectives"
parent: logic
status: draft
---
# LOG-001. Propositions and logical connectives

> Propositions. Negation, conjunction, disjunction, implication.

A [[proposition]] is a declarative statement that is either true or false…

## Flashcards

- When is p → q false? :: Only when p is true and q is false.
```

Read [`guide/SCHEMA.md`](guide/SCHEMA.md) for every field and [`guide/POPULATING.md`](guide/POPULATING.md)
for the step-by-step workflow.

## Features

- **Navigation**: sidebar tree by year → semester → course → lesson, search by title or id, breadcrumbs, previous/next, backlinks on every page.
- **Course map**: courses laid out by semester with prerequisite arrows; select one to see everything it needs and opens, and which courses share concepts or exam questions with it.
- **Link network**: force-directed views of the whole program, one course, one exam or one page.
- **Indexes**: all courses, written/missing lessons, concepts filtered by course, sources table with search, sort and grouping, exams, any custom type.
- **Study**: flashcards with spaced repetition (progress in the browser) and an Anki export; RSVP speed reader; video lists per course.
- **Reading settings**: fonts (incl. OpenDyslexic), size, spacing, width, light/sepia/dark/black-and-white/custom themes, resizable side panel.
- **Feedback**: rate a page, suggest an edit with live preview and diff, attach notes or links. Goes to GitHub issues / web edits; when the page is published as a claude.ai artifact it is stored in the artifact's database with an owner review queue.
- **Configurable**: UI language, period structure (semesters, terms, trimesters), custom node types and colours, id display mapping, disclaimer, licence, features on/off.

## Publish

- **GitHub Pages**: Settings → Pages → Deploy from a branch → `main`, folder `/docs`.
- **Any static host** (Netlify, Cloudflare Pages…): publish `docs/`.
- **claude.ai artifact**: publish `docs/index.html`.

## Licence

Code (`tools/`, `templates/`, the generated page) is under the [MIT licence](LICENSE).
The example content in `content/` and the guides are under [CC BY-SA 4.0](content/LICENSE.md).
OpenDyslexic is under the SIL Open Font License (`tools/assets/fonts/OpenDyslexic-OFL.txt`).
Content you add is yours to license; CC BY-SA 4.0 is suggested for shared study notes.
