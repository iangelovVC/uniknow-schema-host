#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Create a new node file from templates/<type>.md in the conventional folder.

Usage:
    python3 tools/new_node.py course  logic  "Foundations of Logic" --periods 1
    python3 tools/new_node.py lesson  LOGIC-004 "Normal forms" --parent logic
    python3 tools/new_node.py concept tautology "Tautology"
    python3 tools/new_node.py source  rosen-dm "Discrete Mathematics and Its Applications"

Options: --content DIR (default content/), --parent ID, --periods 1,2, --status skeleton|draft
Refuses to overwrite an existing file.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schemalib as S  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDERS = {"program": "00-program", "course": "10-courses", "exam": "20-exams", "concept": "30-concepts",
           "source": "60-sources", "doc": "90-about"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("type")
    ap.add_argument("id")
    ap.add_argument("title")
    ap.add_argument("--content", default=os.path.join(ROOT, "content"))
    ap.add_argument("--parent", default="")
    ap.add_argument("--periods", default="")
    ap.add_argument("--status", default="skeleton")
    a = ap.parse_args()
    if not S.ID_RE.match(a.id) or a.id in S.RESERVED_IDS:
        sys.exit("Bad id %r" % a.id)
    nodes, _ = S.scan(a.content)
    by = {n["id"]: n for n in nodes}
    if a.id in by:
        sys.exit("Id %s already exists: %s" % (a.id, by[a.id]["p"]))
    if a.type == "lesson":
        if a.parent not in by:
            sys.exit("A lesson needs --parent <course or exam id> that exists")
        folder = os.path.join(FOLDERS["exam" if by[a.parent]["type"] == "exam" else "course"], a.parent)
    else:
        folder = FOLDERS.get(a.type, "50-" + a.type)
    tpl = os.path.join(ROOT, "templates", a.type + ".md")
    if not os.path.exists(tpl):
        tpl = os.path.join(ROOT, "templates", "doc.md")
    text = open(tpl, encoding="utf-8").read()
    text = (text.replace("{{id}}", a.id).replace("{{title}}", a.title).replace("{{parent}}", a.parent)
                .replace("{{periods}}", a.periods).replace("{{status}}", a.status).replace("{{type}}", a.type))
    path = os.path.join(a.content, folder, a.id + ".md")
    if os.path.exists(path):
        sys.exit("Exists: " + path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
