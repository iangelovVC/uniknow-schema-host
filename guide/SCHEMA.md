# Schema: how knowledge is stored

Everything lives in `content/` as plain Markdown files with a short YAML header. One file is one
**node**. Links between nodes are wiki links in double square brackets. The folder opens directly
as a linked vault in Obsidian or Logseq, and `tools/build_site.py` turns it into one static page.

## Core idea

The hierarchy **program → course → lesson** is only one view. **Concepts** are atomic and belong to
no course: one concept (for example *function*) is one file that lessons from different courses link
to. That is what turns a pile of notes into a connected schema.

```
program ─┬─ course (periods, prerequisites) ── lesson ──┐
         └─ exam ───────────────────────────── lesson ──┼──► concept ◄── concept
                                                         └──► source
```

## Node types

| `type` | Folder (convention) | Id (convention) | Purpose |
|---|---|---|---|
| `program` | `00-program/` | short slug | The degree or curriculum. One per site. |
| `course` | `10-courses/` | short slug (`logic`) | A discipline, with periods, credits, prerequisites. |
| `lesson` | `10-courses/<course>/` | `PREFIX-NNN` (`LOG-001`) | One syllabus item. Parent is a course **or** an exam. |
| `exam` | `20-exams/` | short slug | A cross-course exam; its questions are lessons. |
| `concept` | `30-concepts/` | slug of the term | Atomic definition, shared across courses. |
| `source` | `60-sources/` | `author-shorttitle` | Book, article, website. |
| `doc` | `90-about/` | slug | Pages about the project (how it is made, licence). |
| *custom* | `50-<type>/` | slug | Any other kind (theorem, case, norm, formula…). Declare it in `site.json → types`. |

Folders are only a convention: the `type:` field decides what a node is. A file without `type:` is a `doc`.

**Ids** may contain letters, digits, `.`, `_`, `-`. Use the id as the file name (`LOG-001.md`). Ids must
be unique across the whole folder and must not equal a reserved view name: `home courses all-courses
lessons concepts exams sources map network study cards read video saved review`. Avoid ids that start
with `lessons- concepts- cards- read- video- network- map- courses- type-`.

## Front matter

A small YAML subset: `key: value`, `key: [a, b]`, block lists (`key:` then `  - a` lines), quoted
strings, `#` comments.

Common to all nodes:

| Field | Values | Notes |
|---|---|---|
| `id` | string | Defaults to the file name. |
| `type` | see above | Defaults to `doc`. |
| `title` | string | Defaults to the first `# ` heading. |
| `status` | `skeleton` → `draft` → `verified` → `mastered` | `skeleton` = only the syllabus wording. `draft` = notes written, not checked. `verified` = checked against the sources (set `last-verified`). `mastered` = personal. |
| `parent` | id | Lessons: their course or exam. `course:` / `exam:` are accepted aliases. Courses and exams default to the program. |
| `order` | number | Sort order among siblings (otherwise file path). |
| `aka` | string | Other names, found by search. |
| `links` | `[id, …]` | Extra links that are not in the body text. |

Per type:

| Type | Field | Notes |
|---|---|---|
| course | `periods: [1, 2]` | Semesters (or terms, quarters…) the course runs in. `semesters:` is an alias. |
| course | `prerequisites: [id, …]` | Courses to study first. Drawn as arrows on the course map. |
| course | `credits`, `short` | Credits (alias `ects`) and an abbreviation shown in tables. |
| lesson | `section` | Part of the course syllabus; groups lessons in the course network. |
| lesson (in exam) | `courses: [id, …]`, `part` | Courses that cover the question; part of the exam syllabus. |
| lesson, concept | `depth` | `0` skeleton · `1` definition · `2` elements and effects · `3` disputes and practice. |
| lesson, concept | `last-verified` | Date of the last check against the sources. |
| source | `author`, `year`, `edition`, `publisher`, `place`, `kind`, `isbn`, `url`, `buy` | `kind`: textbook, monograph, article, chapter, collection, commentary, website, video, lecture. Leave `isbn`/`year` empty until checked. |

Unknown fields are kept in the file and ignored by the site, so you can add your own (`depth`,
`last-verified`, `syllabus:` …).

## Links

- `[[id]]` links to a node and shows its title (lessons show their id). `[[id|label]]` sets the text.
- A link to a missing id is shown greyed out: useful for planned pages. `tools/validate.py` lists them.
- Every page shows its **backlinks** ("pages that link here") and a mini network.
- Typed relations go in a `## Related` section as `- relation:: [[id]]`, for example
  `special-case-of`, `exception-to`, `contrasts-with`, `part-of`, `regulated-by`, `cited-in`.
  The site treats them as ordinary links; Logseq reads them as properties.

## Body

Plain Markdown: `#`–`####` headings, paragraphs, `-` and `1.` lists (two-space indent for sub-items),
`- [ ]` checkboxes, `> ` quotes, pipe tables, fenced code, `**bold**`, `*italic*`, `` `code` ``,
`[text](https://…)`, images `![alt](assets/…)` (files in `content/assets/`) or `https://` images.
Raw HTML is escaped on purpose.

Recommended lesson layout (see `templates/lesson.md`):

1. `> ` the exact syllabus wording
2. `## Definition and place in the system`
3. `## Elements` (or the subject's natural breakdown)
4. `## Disputed points and practice`
5. `## Sources`
6. `## Flashcards`

## Flashcards

Inside any page, a section whose heading is `## Flashcards` (or the `cards.heading` string of the
site language, or `site.json → cardsHeading`) holds one card per list item:

```
## Flashcards

- When is p → q false? :: Only when p is true and q is false.
```

Front and back are separated by ` :: ` (spaces on both sides). Cards may use `<br>`, `<b>`, `<i>`,
`<sub>`, `<sup>`. Bulk cards can also go in `content/cards.tsv`: `front<TAB>back<TAB>page-id[<TAB>guid]`.
The build writes `docs/anki.txt` for Anki import (stable ids, one deck per course).

## Other content files

| File | Purpose |
|---|---|
| `content/site.json` | Site settings (below). Required. |
| `content/videos.json` | `{ "course-id": [ { "title": "…", "url": "https://youtube…", "lesson": "LOG-001" } ] }` |
| `content/cards.tsv` | Optional bulk flashcards. |
| `content/assets/` | Images and files, copied to `docs/assets/`. |
| `content/INDEX.md` | Generated plain index for reading on GitHub. Do not edit. |

Files named `README.md` or starting with `_` are not nodes.

## site.json

| Key | Meaning |
|---|---|
| `id` | Short slug; prefixes browser storage keys and Anki tags. |
| `title`, `shortTitle`, `tagline` | Shown in the sidebar, tab title and home page. `tagline` takes inline Markdown. |
| `lang`, `locale` | HTML language and sort/date locale (`bg-BG`, `en-GB`…). |
| `strings` | UI language file in `tools/i18n/` (`en`, `bg`). |
| `stringOverrides` | `{ "key": "text" }` to change any UI string, e.g. `"period.one": "Term {n}"`. |
| `periodsPerGroup`, `groups` | 2 semesters per year by default. Use 1 for a flat list of terms, 3 for trimesters. `groups` defaults to what the courses need. |
| `types` | Labels and colours: `{ "theorem": { "label": "Theorem", "plural": "Theorems", "color": "#0f7c86", "dark": "#5cc8d0" } }`. Built-in types can be relabelled the same way. |
| `idDisplay` | Show id prefixes differently, e.g. `{ "AP": "АП" }` shows `AP-012` as `АП-012`; search accepts both. |
| `disclaimer` | `{ "title", "short", "text" }` shown on the home page and in the footer; `null` to hide. |
| `home` | `{ "intro": "markdown", "notes": ["…"], "hierarchy": "…" or false }` |
| `license` | `{ "name", "url" }` |
| `repo`, `branch`, `contentDir` | GitHub repository for "edit on GitHub" and issue links. Empty `repo` hides the GitHub fallback. |
| `sourceLinks` | `[ ["Label", "https://…{q}…"] ]` search links on source pages; `{q}` is the ISBN or author + title. |
| `features` | Turn views on or off: `feedback`, `flashcards`, `rsvp`, `video`, `map`, `network`, `bookmarks`. |
