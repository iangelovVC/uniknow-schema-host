# CLAUDE.md – working in uniknow-schema-host

This repository is a **template**: a subject-agnostic engine that turns a folder of Markdown notes
into a navigable study site (program → course → lesson → concept, course map, link network,
flashcards, speed reader, feedback). You will usually be asked to **populate it for a new subject**,
or to change the engine. Read `guide/SCHEMA.md` (the data format) and `guide/POPULATING.md`
(the step-by-step workflow) before writing content.

## Layout

```
content/          ← the ONLY place subject knowledge goes (swap it per subject)
  site.json       ← title, language, periods, types, features
  00-program/ 10-courses/<course>/ 20-exams/<exam>/ 30-concepts/ 50-<custom>/ 60-sources/ 90-about/
tools/            ← engine (MIT): build_site.py, validate.py, new_node.py, schemalib.py,
                    site_template.html, i18n/*.json, assets/fonts
templates/        ← starting files for each node type (used by new_node.py)
docs/             ← BUILD OUTPUT (GitHub Pages serves it). Never edit by hand.
guide/            ← documentation
```

## Commands (Python 3 standard library only)

```bash
python3 tools/validate.py            # check content/ — fix every ERROR, read every warning
python3 tools/build_site.py          # writes docs/index.html, docs/anki.txt, content/INDEX.md
python3 tools/new_node.py lesson LOG-004 "Normal forms" --parent logic
python3 tools/build_site.py other/content --out other/docs   # build another content folder
```

Always run `validate.py` then `build_site.py` after editing content, and commit `docs/` with it.

## Rules for content

1. **Never invent facts that look checkable.** No made-up ISBNs, page numbers, years, editions,
   quotations, case numbers, article numbers or URLs. Leave the field empty and say so. A missing
   value is fine; a wrong one is harmful.
2. **Status is honest.** Notes you write are `draft`. Only a human check against the sources makes a
   page `verified` (with `last-verified: YYYY-MM-DD`). Unwritten syllabus items stay `skeleton`
   and carry only the official wording in a `> ` quote.
3. **Copy syllabus wording exactly**, typos included, and say where it comes from. Do not copy
   textbook or lecture text: summarise in your own words and cite the source as a whole.
4. **Concepts are atomic and shared.** Before creating a concept, search `30-concepts/` for it
   (also by `aka`). Link to it from every lesson that uses it instead of repeating the definition.
5. **One file per node, id = file name.** Ids are stable: renaming an id breaks links and readers'
   saved progress. Prefer adding `aka:` over renaming.
6. **Say that AI wrote it.** Keep the `disclaimer` in `site.json` and a `90-about/` page that
   explains how the content was produced and that it is unchecked until marked `verified`.
7. Flashcards: 2–8 per lesson, one fact each, in the page's `## Flashcards` section (`front :: back`).
8. Keep the UI in the subject's language: set `lang`, `locale`, `strings` in `site.json`; add a
   `tools/i18n/<lang>.json` (copy `en.json`, translate the values, keep the keys) if it does not exist.
   Use the owner's preferred terms (e.g. a Bulgarian owner may prefer „схема“ over „граф“).

## Rules for the engine

- `tools/site_template.html` is one file, no build step, no dependencies, ES5-style JS. Keep it so:
  the output must open from disk (`file://`) and as a claude.ai artifact.
- Every user-visible string goes through `T("key")` with the key in **every** `tools/i18n/*.json`.
- Nothing subject-specific in `tools/`. Subject behaviour belongs in `site.json` or content.
- After changing the engine: `python3 tools/validate.py && python3 tools/build_site.py`, then open
  `docs/index.html` and click through home, a course, a lesson, the map, the network, flashcards.
- Licence: code MIT (`LICENSE`), example content CC BY-SA 4.0 (`content/LICENSE.md`).

## Publishing

- GitHub Pages: Settings → Pages → Deploy from a branch → `main` / `/docs`.
- As a claude.ai artifact: publish `docs/index.html` (fonts fall back if `docs/fonts/` is absent).
  In an artifact the rating bar stores votes, suggested edits and attachments in the artifact's
  database (`fb/`, `sug/`, `att/`, `rev/`), and the owner approves edits at `#review`. Approved edits
  show as an overlay until someone merges them into `content/` and rebuilds.
