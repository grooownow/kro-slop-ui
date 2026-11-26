#!/usr/bin/env python3
"""Rendered page text for the copy review (family C in references/patterns.md).

  copy_scan.py <run> [--url <url>] [--no-render]

1. Renders the page in headless Chrome (--dump-dom) into <run>/rendered.html,
   so client-rendered sites have text too. Without Chrome, or with
   --no-render, it falls back to the served HTML (no JS).
2. Writes <run>/copy.md: the visible text in document order (headings,
   paragraphs, list items, buttons). Plain text, no judgments: read it in the
   visual pass (SKILL.md step 2).
3. Writes <run>/copy.json: machine hints for step 3 — groups of sibling blocks
   with their length/sentence stats (C11), phrasebook hits (C12), question
   headings (C13), adjective triplets (C14), antithesis lines (C15), buzzwords
   (C01), theater phrases (C03), sentence rhythm. Hints, not findings.

Prints only status, not the hints.
"""
import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import copy_rules as R  # noqa: E402

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SKIP = {"script", "style", "noscript", "svg", "template", "iframe", "canvas", "head", "select", "option"}
INLINE = {"a", "abbr", "b", "bdi", "bdo", "br", "cite", "code", "data", "dfn", "em", "i", "img", "kbd", "mark", "q",
          "s", "samp", "small", "span", "strong", "sub", "sup", "time", "u", "var", "wbr", "picture", "source", "del", "ins"}
LEAF = {"h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "blockquote", "figcaption", "dt", "dd", "td", "th",
        "button", "label", "summary", "caption", "legend"}
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
SENT_SPLIT = re.compile(r"(?<=[.!?…])\s+(?=[\"«“(A-ZА-ЯЁ0-9])")
WORD = re.compile(r"[\w’'-]+", re.U)


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.children, self.parent = tag, attrs, [], parent


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {}, None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, dict(attrs), self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, dict(attrs), self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        if data.strip():
            self.cur.children.append(data)


def hidden(n):
    a = n.attrs
    if "hidden" in a or a.get("aria-hidden") == "true" or a.get("type") == "hidden":
        return True
    st = (a.get("style") or "").replace(" ", "").lower()
    return "display:none" in st or "visibility:hidden" in st


def elements(n):
    return [c for c in n.children if isinstance(c, Node) and c.tag not in SKIP and not hidden(c)]


def text(n):
    out = []

    def walk(x):
        for c in x.children:
            if isinstance(c, str):
                out.append(c)
            elif c.tag not in SKIP and not hidden(c):
                if c.tag == "br":
                    out.append(" ")
                walk(c)
                if c.tag not in INLINE:
                    out.append(" ")
    walk(n)
    return " ".join(" ".join(out).split())


def all_inline(n):
    return all(isinstance(c, str) or c.tag in SKIP or (c.tag in INLINE and all_inline(c)) for c in n.children)


def inside(n, tags):
    p = n.parent
    while p is not None:
        if p.tag in tags or (p.attrs.get("role") in ("navigation", "contentinfo")):
            return True
        p = p.parent
    return False


def blocks(root):
    """Visible text blocks in document order: (kind, text, node)."""
    out = []

    def walk(n):
        for c in n.children:
            if isinstance(c, str):
                t = " ".join(c.split())
                if len(t) > 2:
                    out.append(("text", t, n))
                continue
            if c.tag in SKIP or hidden(c):
                continue
            if c.tag in LEAF or (c.tag not in INLINE and c.children and all_inline(c)):
                t = text(c)
                if t:
                    out.append((c.tag, t, c))
                continue
            if c.tag == "a" and all_inline(c):
                t = text(c)
                if t:
                    out.append(("a", t, c))
                continue
            walk(c)
    walk(root)
    return out


def shape(n, depth=2):
    if depth == 0:
        return n.tag
    return (n.tag, tuple(shape(c, depth - 1) for c in elements(n)))


def sentences(t):
    return [s for s in SENT_SPLIT.split(t) if WORD.search(s)]


def words(t):
    return len(WORD.findall(t))


def cv(xs):
    if len(xs) < 2 or statistics.mean(xs) == 0:
        return None
    return round(statistics.pstdev(xs) / statistics.mean(xs), 2)


def first_word(t):
    m = WORD.search(t)
    return m.group(0).lower() if m else ""


def item_parts(n):
    """Heading and body of one card/block."""
    bl = [(k, t) for k, t, _ in blocks(n) if k not in ("button", "a")]
    if not bl:
        return "", ""
    head_i = next((i for i, (k, _) in enumerate(bl) if k in HEADINGS or k in ("dt", "strong", "b")), None)
    if head_i is None and len(bl) > 1 and words(bl[0][1]) <= 8:
        head_i = 0
    head = bl[head_i][1] if head_i is not None else ""
    body = " ".join(t for i, (_, t) in enumerate(bl) if i != head_i)
    return head, body


def groups(root):
    found, seen = [], set()

    def walk(n):
        kids = elements(n)
        by_shape = {}
        for c in kids:
            by_shape.setdefault(shape(c), []).append(c)
        for items in by_shape.values():
            if len(items) < 3 or inside(items[0], {"nav", "footer"}):
                continue
            parts, texts = [], set()
            for it in items:
                h, b = item_parts(it)
                if words(b) < 4 or (h, b) in texts:
                    continue
                texts.add((h, b))
                parts.append((h, b))
            key = tuple(parts)
            if len(parts) < 3 or key in seen:
                continue
            seen.add(key)
            bw = [words(b) for _, b in parts]
            sc = [len(sentences(b)) for _, b in parts]
            hw = [words(h) for h, _ in parts if h]
            fw = Counter(first_word(b) for _, b in parts).most_common(1)[0]
            hfw = Counter(first_word(h) for h, _ in parts if h).most_common(1)
            c = cv(bw)
            found.append({
                "items": len(parts),
                "container": f"{n.tag}.{(n.attrs.get('class') or '').split()[0] if n.attrs.get('class') else ''}".rstrip("."),
                "body_words": bw,
                "body_words_cv": c,
                "sentences": sc,
                "same_sentence_count": len(set(sc)) == 1,
                "heading_words": hw,
                "body_first_word": {"word": fw[0], "share": round(fw[1] / len(parts), 2)},
                "heading_first_word": {"word": hfw[0][0], "share": round(hfw[0][1] / len(parts), 2)} if hfw else None,
                "uniform": bool(c is not None and c <= 0.2 and len(set(sc)) == 1 and statistics.mean(bw) >= 8),
                "near_uniform": bool(c is not None and c <= 0.35 and len(set(sc)) == 1),
                "texts": [{"heading": h[:120], "body": b[:240]} for h, b in parts[:8]],
            })
        for c in kids:
            walk(c)
    walk(root)
    found.sort(key=lambda g: (not g["uniform"], g["body_words_cv"] if g["body_words_cv"] is not None else 9))
    return found[:12]


def hits_with_context(rx, txt, limit=15):
    out, seen = [], set()
    for m in rx.finditer(txt):
        k = m.group(0).strip().lower()
        if k in seen:
            continue
        seen.add(k)
        a, b = max(0, m.start() - 60), min(len(txt), m.end() + 60)
        out.append({"phrase": m.group(0).strip(), "context": "…" + txt[a:b].strip() + "…"})
        if len(out) >= limit:
            break
    return out


def find_chrome():
    for c in [os.environ.get("CHROME_BIN"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium",
              shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chromium-browser")]:
        if c and Path(c).exists():
            return c
    return None


def render(url, out):
    chrome = find_chrome()
    if not chrome:
        return "Chrome/Chromium not found (set CHROME_BIN)"
    with tempfile.TemporaryDirectory(prefix="kro-slop-ui-chrome-") as prof:
        try:
            p = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                                "--hide-scrollbars", "--window-size=1280,2400", "--virtual-time-budget=12000",
                                f"--user-data-dir={prof}", "--dump-dom", url],
                               capture_output=True, text=True, timeout=90)
        except subprocess.TimeoutExpired:
            return "timeout after 90s"
    if p.returncode != 0 or len(p.stdout) < 200:
        return f"failed ({p.returncode}): {p.stderr.strip()[-200:]}"
    out.write_text(p.stdout)
    return "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--url")
    ap.add_argument("--no-render", action="store_true")
    a = ap.parse_args()
    run = Path(a.run)
    url = a.url
    if not url and (run / "scan-status.json").exists():
        url = json.loads((run / "scan-status.json").read_text()).get("url")
    status = {}

    rendered = run / "rendered.html"
    if url and not a.no_render and not rendered.exists():
        status["render"] = render(url, rendered)
    source = "rendered DOM (headless Chrome)" if rendered.exists() else None
    if source:
        html = rendered.read_text(errors="replace")
    elif url:
        from fingerprint import fetch
        try:
            html, _ = fetch(url)
            (run / "served.html").write_text(html)
            source = "served HTML (no JS)"
        except Exception as e:
            status["fetch"] = f"{type(e).__name__}: {e}"
            html = ""
    else:
        status["error"] = "no URL and no rendered.html"
        html = ""

    t = Tree()
    t.feed(html)
    bl = blocks(t.root)

    lines, last, menu = [], None, []

    def flush():
        if menu:
            items = list(dict.fromkeys(menu))
            lines.append("[меню] " + " · ".join(items[:20]) + (" …" if len(items) > 20 else ""))
            menu.clear()
    for kind, txt, node in bl:
        if kind in ("a", "button", "li", "text") and inside(node, {"nav", "header"}):
            menu.append(txt[:60])
            continue
        flush()
        prefix = {"h1": "# ", "h2": "## ", "h3": "### ", "h4": "#### ", "h5": "#### ", "h6": "#### ",
                  "li": "- ", "button": "[кнопка] ", "a": "[ссылка] ", "blockquote": "> "}.get(kind, "")
        line = prefix + txt
        if line != last:
            lines.append(line)
        last = line
    flush()
    full = " ".join(txt for _, txt, _ in bl)
    cyr = sum(1 for ch in full if "а" <= ch.lower() <= "я" or ch in "ёЁ")
    lat = sum(1 for ch in full if "a" <= ch.lower() <= "z")

    md = [f"# Текст страницы: {url or run.name}", "",
          f"Источник: {source or 'нет'}. Символов: {len(full)}.", ""]
    if len(full) < 300:
        md += ["Текста почти нет: страница не отрисовалась или текст внутри картинок. Читай тексты со скриншотов.", ""]
    md += lines
    body = "\n".join(md)
    if len(body) > 40000:
        body = body[:40000] + "\n\n…(обрезано)"
    (run / "copy.md").write_text(body + "\n")

    headings = [txt for kind, txt, _ in bl if kind in HEADINGS]
    short = headings + [txt for kind, txt, _ in bl if kind not in HEADINGS and len(txt) <= 120]
    prose = [txt for kind, txt, n in bl if kind in ("p", "li", "dd", "blockquote", "text", "div", "td")
             and not inside(n, {"nav", "footer"}) and words(txt) >= 4]
    sent_lens = [words(s) for p in prose for s in sentences(p)]
    copy = {
        "source": source,
        "visible_text_chars": len(full),
        "language": "ru" if cyr > lat else "en",
        "uniform_groups": groups(t.root),                                              # C11
        "phrasebook": hits_with_context(R.PHRASEBOOK_RU, full) + hits_with_context(R.PHRASEBOOK_EN, full),  # C12
        "question_headings": [h for h in headings if R.QUESTION_HEADING.search(h)][:12],  # C13
        "stock_question_headings": [h for h in headings if R.STOCK_QUESTION.search(h)][:12],
        "adjective_triplets": hits_with_context(R.ADJ_TRIPLET_RU, full, 10) + hits_with_context(R.ADJ_TRIPLET_EN, full, 10),  # C14
        "antithesis": [s for s in dict.fromkeys(short) if R.ANTITHESIS.search(s)][:10],  # C15
        "buzzwords": R.find_all(R.BUZZ_RU, full) + R.find_all(R.BUZZ_EN, full),    # C01
        "theater_phrases": hits_with_context(R.THEATER, full, 8),                 # C03
        "rhythm": {
            "sentences": len(sent_lens),
            "mean_words": round(statistics.mean(sent_lens), 1) if sent_lens else None,
            "cv": cv(sent_lens),
            "note": "cv below ~0.35 over 30+ sentences = flat, even rhythm; supports C11, never scored alone",
        },
        "headings": headings[:30],
    }
    (run / "copy.json").write_text(json.dumps(copy, ensure_ascii=False, indent=2))
    status.update({"source": source, "text_chars": len(full), "copy_md": str(run / "copy.md")})
    print(json.dumps(status, ensure_ascii=False))


if __name__ == "__main__":
    main()
