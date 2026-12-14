#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check a content folder against the schema (guide/SCHEMA.md) before building.

Usage:  python3 tools/validate.py [content] [--strict]
Exit code 1 if there are errors (or warnings, with --strict).
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schemalib as S  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("content", nargs="?", default=os.path.join(ROOT, "content"))
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    a = ap.parse_args()
    content = os.path.abspath(a.content)
    cfg = S.load_config(content)
    nodes, _ = S.scan(content, cfg)
    by, err, warn = {}, [], []
    E = lambda n, m: err.append("%s: %s" % (n["p"], m))
    W = lambda n, m: warn.append("%s: %s" % (n["p"], m))

    for k in ("id", "title", "lang"):
        if not cfg.get(k):
            err.append("site.json: missing \"%s\"" % k)
    known = set(S.BUILTIN_TYPES) | set((cfg.get("types") or {}).keys())

    for n in nodes:
        if n["id"] in by:
            E(n, "duplicate id %s (also in %s)" % (n["id"], by[n["id"]]["p"]))
        by[n["id"]] = n
    for n in nodes:
        i, t, m = n["id"], n["type"], n["_meta"]
        if not S.ID_RE.match(i):
            E(n, "id %r: use letters, digits, '.', '_' or '-' only" % i)
        if i in S.RESERVED_IDS:
            E(n, "id %r is a reserved route name" % i)
        if i.startswith(S.RESERVED_PREFIXES):
            W(n, "id %r starts with a reserved route prefix; prefer another id" % i)
        if os.path.splitext(os.path.basename(n["p"]))[0] != i:
            W(n, "file name differs from id %r" % i)
        if "type" not in m:
            W(n, "no type: treated as doc")
        if t not in known:
            W(n, "type %r is not built in and not declared in site.json → types" % t)
        if not m.get("title"):
            W(n, "no title in front matter")
        if n["status"] and n["status"] not in S.STATUSES:
            E(n, "status %r not one of %s" % (n["status"], ", ".join(S.STATUSES)))
        p = n["parent"]
        if p and p not in by:
            E(n, "parent %r does not exist" % p)
        if t == "lesson":
            if not p:
                E(n, "lesson without parent (course or exam)")
            elif p in by and by[p]["type"] not in ("course", "exam"):
                E(n, "lesson parent %r is a %s, not a course or exam" % (p, by[p]["type"]))
        if t == "course" and not n.get("per") and "periods" not in m and "semesters" not in m:
            W(n, "course without periods: listed under 'Other courses'")
        for key in ("crs", "pre"):
            for x in n.get(key, []):
                if x not in by:
                    E(n, "%s → %r does not exist" % ("courses" if key == "crs" else "prerequisites", x))
                elif by[x]["type"] != "course":
                    E(n, "%s → %r is not a course" % ("courses" if key == "crs" else "prerequisites", x))
        for x in S.links(n["b"]):
            if x not in by:
                W(n, "link [[%s]] has no target (shown greyed out)" % x)
        if t == "source":
            isbn = (n.get("m") or {}).get("isbn", "")
            if isbn and not re.match(r"^[0-9Xx-]{9,17}$", isbn):
                W(n, "isbn %r looks malformed" % isbn)
        if t in ("lesson", "concept") and n["status"] in ("draft", "verified") and len(n["b"].strip()) < 80:
            W(n, "status %s but body is almost empty" % n["status"])
        if n["status"] == "verified" and not m.get("last-verified"):
            W(n, "status verified without last-verified date")

    cards, cp = S.cards(content, nodes, S.card_headings(cfg))
    warn += cp
    for v in err:
        print("ERROR  ", v)
    for v in warn:
        print("warning", v)
    print("%d nodes, %d cards: %d errors, %d warnings" % (len(nodes), len(cards), len(err), len(warn)))
    sys.exit(1 if err or (a.strict and warn) else 0)


if __name__ == "__main__":
    main()
