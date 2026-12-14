---
id: how-it-was-made
type: doc
title: "How this site is made"
order: 1
---
# How this site is made

Every page is a Markdown file in `content/`, with a short YAML header. `python3 tools/build_site.py`
turns the folder into the single page you are reading.

- The hierarchy is **program → course → lesson → concept**; exams group questions across courses.
- Links in double square brackets, such as [[set]], connect pages; every page lists the pages that link to it.
- Flashcards are written inside the pages, in a `## Flashcards` section.

See `guide/SCHEMA.md` in the repository for the full format.
