# -*- coding: utf-8 -*-
"""Shared helpers: read a content folder into a list of nodes.

Used by build_site.py, validate.py and new_node.py. Python 3 standard library only.
The file format is described in guide/SCHEMA.md.
"""
import hashlib
import json
import os
import re

BUILTIN_TYPES = ["program", "course", "exam", "lesson", "concept", "source", "doc"]
TYPE_RANK = {"program": 0, "course": 1, "exam": 2, "lesson": 3, "concept": 4, "source": 7, "doc": 8}
STATUSES = ["skeleton", "draft", "verified", "mastered"]
# Files and folders under content/ that are never nodes.
SKIP_DIRS = {"assets", ".git", "node_modules"}
SKIP_FILES = {"INDEX.md", "README.md", "LICENSE.md"}
# Hash routes used by the site itself; node ids must not equal these.
RESERVED_IDS = {"home", "courses", "all-courses", "lessons", "concepts", "exams", "sources", "map", "network",
                "study", "cards", "read", "video", "saved", "review"}
RESERVED_PREFIXES = ("lessons-", "concepts-", "cards-", "read-", "video-", "network-", "map-", "courses-", "type-")
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
SOURCE_FIELDS = ("author", "year", "publisher", "place", "kind", "isbn", "url", "buy", "edition")
DEFAULT_CARD_HEADINGS = ("Flashcards", "Карти", "Флашкарти")


def parse_value(v):
    v = v.strip()
    if not v:
        return ""
    if v.startswith("[") and v.endswith("]"):
        return [parse_value(x) for x in split_list(v[1:-1]) if x.strip()]
    if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'":
        if v[0] == '"':
            try:
                return json.loads(v)
            except ValueError:
                pass
        return v[1:-1]
    return v


def split_list(s):
    out, cur, q = [], "", ""
    for ch in s:
        if q:
            cur += ch
            if ch == q:
                q = ""
        elif ch in "\"'":
            q = ch
            cur += ch
        elif ch == ",":
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


def front(text):
    """Split '---' YAML front matter (a small subset: scalars, [inline, lists], block lists) from the body."""
    meta = {}
    text = text.replace("\r\n", "\n")
    if text.startswith("﻿"):
        text = text[1:]
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end > 0:
            key = None
            for ln in text[4:end].split("\n"):
                if not ln.strip() or ln.lstrip().startswith("#"):
                    continue
                m = re.match(r"^\s+-\s+(.*)$", ln)
                if m and key is not None:
                    if not isinstance(meta.get(key), list):
                        meta[key] = []
                    meta[key].append(parse_value(m.group(1)))
                    continue
                if ":" in ln and not ln.startswith(" "):
                    k, v = ln.split(":", 1)
                    key = k.strip()
                    meta[key] = parse_value(v)
            text = text[end + 4:].lstrip("\n")
    return meta, text


def as_list(v):
    if v is None or v == "":
        return []
    return v if isinstance(v, list) else [x.strip() for x in str(v).split(",") if x.strip()]


def as_ints(v):
    out = []
    for x in as_list(v):
        try:
            out.append(int(str(x).strip()))
        except ValueError:
            pass
    return out


def load_config(content):
    p = os.path.join(content, "site.json")
    if not os.path.exists(p):
        raise SystemExit("Missing %s (copy it from content/ of this repository)" % p)
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def card_headings(cfg, strings=None):
    h = cfg.get("cardsHeading")
    hs = list(DEFAULT_CARD_HEADINGS)
    if h:
        hs.insert(0, h)
    if strings and strings.get("cards.heading"):
        hs.insert(0, strings["cards.heading"])
    return hs


def scan(content, cfg=None):
    """Return (nodes, problems). Each node is a dict ready for the site."""
    cfg = cfg or {}
    nodes, problems = [], []
    for d, dirs, files in os.walk(content):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and not x.startswith((".", "_")))
        rel = os.path.relpath(d, content)
        for f in sorted(files):
            if not f.endswith(".md") or f in SKIP_FILES or f.startswith("_"):
                continue
            path = os.path.join(d, f)
            with open(path, encoding="utf-8") as fh:
                meta, body = front(fh.read())
            relp = os.path.normpath(os.path.join(rel, f)).replace(os.sep, "/")
            nid = str(meta.get("id") or os.path.splitext(f)[0])
            typ = str(meta.get("type") or "doc")
            title = meta.get("title")
            if not title:
                m = re.search(r"^# (.+)$", body, re.M)
                title = m.group(1).strip() if m else nid
            node = {"id": nid, "type": typ, "title": str(title), "status": str(meta.get("status", "")),
                    "parent": str(meta.get("parent") or meta.get("course") or meta.get("exam") or ""),
                    "b": body, "p": relp, "_meta": meta}
            per = as_ints(meta.get("periods", meta.get("semesters")))
            if per:
                node["per"] = sorted(per)
            for key, short in (("courses", "crs"), ("prerequisites", "pre"), ("links", "links")):
                v = as_list(meta.get(key))
                if v:
                    node[short] = [str(x) for x in v]
            for key, short in (("credits", "credits"), ("ects", "credits"), ("short", "abbr"), ("abbr", "abbr"),
                               ("section", "sec"), ("part", "part"), ("number", "num"), ("aka", "aka"), ("order", "order")):
                if meta.get(key) not in (None, "") and short not in node:
                    node[short] = meta[key] if not isinstance(meta[key], list) else ", ".join(map(str, meta[key]))
            src = {k: str(meta[k]) for k in SOURCE_FIELDS if meta.get(k) not in (None, "")}
            if src:
                node["m"] = src
            nodes.append(node)
    # default parent: the program, for courses and exams
    prog = next((n["id"] for n in nodes if n["type"] == "program"), "")
    for n in nodes:
        if not n["parent"] and n["type"] in ("course", "exam") and prog:
            n["parent"] = prog

    def okey(n):
        try:
            o = float(n.get("order"))
        except (TypeError, ValueError):
            o = 1e9
        return (TYPE_RANK.get(n["type"], 5), o, n["p"])
    nodes.sort(key=okey)
    return nodes, problems


def section(body, headings):
    """Lines of the first '## <heading>' section whose heading is in headings."""
    out, on = [], False
    for ln in body.split("\n"):
        m = re.match(r"^##\s+(.+?)\s*$", ln)
        if m:
            on = m.group(1).strip() in headings
            continue
        if on:
            out.append(ln)
    return out


def course_of(nid, by):
    n = by.get(nid)
    if not n:
        return ""
    if n["type"] == "course":
        return nid
    if n["type"] == "lesson" and by.get(n["parent"], {}).get("type") == "course":
        return n["parent"]
    return ""


def guid(*parts):
    return hashlib.sha1("␟".join(parts).encode("utf-8")).hexdigest()[:12]


def cards(content, nodes, headings):
    """Flashcards from '## Flashcards' sections (`- front :: back`) and from content/cards.tsv."""
    by = {n["id"]: n for n in nodes}
    out, problems = [], []
    for n in nodes:
        for ln in section(n["b"], headings):
            m = re.match(r"^\s*[-*]\s+(.+?)\s+::\s+(.+?)\s*$", ln)
            if m:
                out.append([guid(n["id"], m.group(1)), m.group(1), m.group(2), n["id"], course_of(n["id"], by)])
            elif ln.strip().startswith(("- ", "* ")):
                problems.append("%s: flashcard line without ' :: ' separator: %s" % (n["p"], ln.strip()[:60]))
    tsv = os.path.join(content, "cards.tsv")
    if os.path.exists(tsv):
        with open(tsv, encoding="utf-8") as fh:
            for i, ln in enumerate(fh, 1):
                if ln.startswith("#") or not ln.strip():
                    continue
                f = ln.rstrip("\n").split("\t")
                if len(f) < 2:
                    problems.append("cards.tsv:%d: needs at least front<TAB>back" % i)
                    continue
                page = f[2].strip() if len(f) > 2 else ""
                if page and page not in by:
                    problems.append("cards.tsv:%d: unknown page id %s" % (i, page))
                out.append([f[3].strip() if len(f) > 3 and f[3].strip() else guid("tsv", f[0]), f[0], f[1], page, course_of(page, by)])
    return out, problems


WIKILINK = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]")


def links(body):
    return [m.group(1).strip() for m in WIKILINK.finditer(body)]
