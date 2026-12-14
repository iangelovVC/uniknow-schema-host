#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the static site: one self-contained docs/index.html that renders the whole schema.

Usage (from the repository root):
    python3 tools/build_site.py                 # reads content/, writes docs/
    python3 tools/build_site.py path/to/content --out path/to/site

Needs only the Python 3 standard library. Re-run after editing any note.
Also writes docs/anki.txt (flashcards for Anki) and content/INDEX.md (a plain index readable on GitHub).
"""
import argparse
import html
import json
import os
import re
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schemalib as S  # noqa: E402

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)

# Default colours per node type: (light, dark). Override in site.json → types.<type>.color / .dark
COLORS = {"program": ("#b0343c", "#ee7c84"), "course": ("#1c5d8c", "#6fb3e0"), "exam": ("#7a3f8f", "#c592d8"),
          "lesson": ("#2f7d5b", "#6cc49a"), "concept": ("#8a5a12", "#e0b25c"), "source": ("#5a6878", "#93a1b2"),
          "doc": ("#5a6878", "#93a1b2")}
EXTRA = [("#0f7c86", "#5cc8d0"), ("#a14a7b", "#e08cbc"), ("#4f6b12", "#a8c968"), ("#7a5c3a", "#c9a77f"), ("#3f4fa8", "#9aa6ee")]


def load_strings(cfg):
    lang = cfg.get("strings") or cfg.get("lang") or "en"
    base = os.path.join(TOOLS, "i18n", "en.json")
    with open(base, encoding="utf-8") as f:
        st = json.load(f)
    p = lang if os.path.isabs(str(lang)) else os.path.join(TOOLS, "i18n", "%s.json" % lang)
    if lang != "en" and os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            st.update(json.load(f))
    elif lang != "en":
        print("warning: no tools/i18n/%s.json, using English strings" % lang)
    st.update(cfg.get("stringOverrides") or {})
    return st


def type_css(cfg, types):
    conf = cfg.get("types") or {}
    light, dark, cls, k = [], [], [], 0
    for t in types:
        c = conf.get(t) or {}
        if t in COLORS:
            lc, dc = COLORS[t]
        else:
            lc, dc = EXTRA[k % len(EXTRA)]
            k += 1
        lc, dc = c.get("color", lc), c.get("dark", c.get("color", dc))
        light.append("--k-%s:%s" % (t, lc))
        dark.append("--k-%s:%s" % (t, dc))
        cls.append(".t-%s{background:var(--k-%s)}" % (t, t))
    bw = ";".join("--k-%s:#%s" % (t, ["000", "333", "555", "444", "666"][i % 5]) for i, t in enumerate(types))
    return "\n".join([":root{%s}" % ";".join(light),
                      '@media (prefers-color-scheme: dark){:root:not([data-theme="light"]):not([data-theme="sepia"]):not([data-theme="bw"]){%s}}' % ";".join(dark),
                      ':root[data-theme="dark"]{%s}' % ";".join(dark),
                      ':root[data-theme="bw"]{%s}' % bw, "".join(cls)])


def anki(cards, by, cfg):
    deck_root = re.sub(r"[:\t\n]", " ", cfg.get("shortTitle") or cfg.get("title") or "Deck")
    L = ["#separator:tab", "#html:true", "#notetype:Basic", "#guid column:1", "#deck column:4", "#tags column:5"]
    for g, f, b, page, course in cards:
        deck = deck_root + ("::" + re.sub(r"[:\t\n]", " ", by[course]["title"]) if course else "")
        tags = " ".join(x for x in [cfg.get("id", "uniknow"), course, page] if x)
        L.append("\t".join(x.replace("\t", " ").replace("\n", "<br>") for x in [g, f, b, deck, tags]))
    return "\n".join(L) + "\n"


def index_md(nodes, cfg, st):
    by = {n["id"]: n for n in nodes}
    les = {}
    for n in nodes:
        if n["type"] == "lesson":
            les.setdefault(n["parent"], []).append(n)
    T = lambda k, **v: re.sub(r"\{(\w+)\}", lambda m: str(v.get(m.group(1), m.group(0))), st.get(k, k))
    link = lambda n, label=None: "[%s](%s)" % (label or n["title"], n["p"].replace(" ", "%20"))
    courses = [n for n in nodes if n["type"] == "course"]
    ppg = max(1, int(cfg.get("periodsPerGroup", 2)))
    maxp = max([p for c in courses for p in c.get("per", [])] or [0])
    groups = int(cfg.get("groups") or -(-maxp // ppg))
    L = ["# " + cfg.get("title", ""), "", T("index.generated"), ""]
    for g in range(1, groups + 1):
        if ppg > 1:
            L += ["## " + T("period.group", n=g), ""]
        for s in range((g - 1) * ppg + 1, g * ppg + 1):
            cs = [c for c in courses if s in c.get("per", [])]
            if not cs:
                continue
            L += [("### " if ppg > 1 else "## ") + T("period.one", n=s), ""]
            for c in cs:
                ls = les.get(c["id"], [])
                d = sum(1 for x in ls if x["status"] not in ("", "skeleton"))
                L.append("- **%s** · %s" % (link(c), T("course.progress", d=d, n=len(ls)) if ls else T("course.skeletonOnly")))
                if ls and c["per"][0] == s:
                    L += ["  - %s %s%s" % (link(x, x["id"]), x["title"], " ✎" if x["status"] not in ("", "skeleton") else "") for x in ls]
            L.append("")
    other = [c for c in courses if not c.get("per")]
    if other:
        L += ["## " + T("nav.noPeriod"), ""] + ["- **%s**" % link(c) for c in other] + [""]
    exams = [n for n in nodes if n["type"] == "exam"]
    if exams:
        L += ["## " + st.get("types.exam", "Exams"), ""]
        L += ["- %s · %s" % (link(e), T("exams.qs", n=len(les.get(e["id"], [])))) for e in exams] + [""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content", nargs="?", default=os.path.join(ROOT, "content"))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs"))
    ap.add_argument("--no-index", action="store_true", help="do not write content/INDEX.md")
    a = ap.parse_args()
    content, out = os.path.abspath(a.content), os.path.abspath(a.out)

    cfg = S.load_config(content)
    st = load_strings(cfg)
    nodes, _ = S.scan(content, cfg)
    ids = [n["id"] for n in nodes]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        sys.exit("Duplicate ids: " + ", ".join(dupes) + "  (run tools/validate.py for details)")
    by = {n["id"]: n for n in nodes}
    cards, cproblems = S.cards(content, nodes, S.card_headings(cfg, st))
    for p in cproblems:
        print("warning:", p)
    videos = {}
    vp = os.path.join(content, "videos.json")
    if os.path.exists(vp):
        with open(vp, encoding="utf-8") as f:
            videos = json.load(f)

    types = [t for t in S.BUILTIN_TYPES]
    for n in nodes:
        if n["type"] not in types:
            types.append(n["type"])
    for t in (cfg.get("types") or {}):
        if t not in types:
            types.append(t)

    public_cfg = {k: v for k, v in cfg.items() if not k.startswith("_")}
    for n in nodes:
        n.pop("_meta", None)
    data = {"config": public_cfg, "strings": st, "nodes": nodes, "order": ids, "cards": cards, "videos": videos}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    with open(os.path.join(TOOLS, "site_template.html"), encoding="utf-8") as f:
        tpl = f.read()
    assert "/*DATA*/" in tpl and "/*TYPECSS*/" in tpl
    desc = re.sub(r"[\[\]*`]|\(https?://[^)]*\)", "", cfg.get("tagline") or cfg.get("title", ""))
    page = (tpl.replace("%%LANG%%", html.escape(cfg.get("lang", "en")))
               .replace("%%TITLE%%", html.escape(cfg.get("title", "")))
               .replace("%%DESC%%", html.escape(desc))
               .replace("/*TYPECSS*/", type_css(cfg, types))
               .replace("/*BUILD*/0", str(int(time.time() * 1000)))
               .replace("/*DATA*/", blob))

    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    open(os.path.join(out, ".nojekyll"), "w").close()
    fonts = os.path.join(TOOLS, "assets", "fonts")
    if os.path.isdir(fonts):
        shutil.copytree(fonts, os.path.join(out, "fonts"), dirs_exist_ok=True)
    assets = os.path.join(content, "assets")
    if os.path.isdir(assets):
        shutil.copytree(assets, os.path.join(out, "assets"), dirs_exist_ok=True)
    if cards:
        with open(os.path.join(out, "anki.txt"), "w", encoding="utf-8") as f:
            f.write(anki(cards, by, cfg))
    if not a.no_index:
        with open(os.path.join(content, "INDEX.md"), "w", encoding="utf-8") as f:
            f.write(index_md(nodes, cfg, st) + "\n")
    print("pages: %d | cards: %d | size: %d KB -> %s" % (len(nodes), len(cards), os.path.getsize(os.path.join(out, "index.html")) // 1024, os.path.join(out, "index.html")))


if __name__ == "__main__":
    main()
