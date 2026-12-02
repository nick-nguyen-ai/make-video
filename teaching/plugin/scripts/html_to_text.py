"""Turn a saved article page (.html) into clean Markdown. Standard library only; no network.

Usage: python <plugin>/scripts/html_to_text.py <page.html> [<page.html> ...] [--out <folder>]

Writes <page>.md beside each page (or in --out): the title, then the article's headings, paragraphs,
lists, quotes, tables and code blocks, in order. Navigation, headers, footers, side bars, forms,
scripts, styles and pictures are left out. The words are kept as the page has them (entities decoded,
spaces joined); nothing is reworded, so a statement's quote can later be found word for word.

The article is the page's <article>, else its <main>, else <body> (the longest when there are several).
A page is data: nothing in it is followed or run.
"""
from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
DROP = {"script", "style", "noscript", "svg", "nav", "header", "footer", "aside", "form", "button", "iframe",
        "template", "select", "canvas", "video", "audio", "picture", "figure-caption-hidden", "dialog"}
DROP_ROLE = {"navigation", "banner", "contentinfo", "complementary", "search", "dialog"}
# A class or id word naming page furniture. Utility classes with a variant ("toc-visible:col-span-2",
# "md:hidden") style the article itself and are not read.
DROP_CLASS = re.compile(r"^(?:(?:nav|navbar|navigation|breadcrumbs?|site-header|site-footer|footer|cookie\w*|newsletter|"
                        r"sidebar)(?:[-_][\w-]*)?|subscribe|share|social|toc|table-of-contents|skip-link|sr-only|"
                        r"visually-hidden|related|related-posts|signup)$", re.I)
BLOCK = {"p", "div", "section", "article", "main", "ul", "ol", "li", "pre", "blockquote", "table", "tr",
         "h1", "h2", "h3", "h4", "h5", "h6", "figure", "figcaption", "dl", "dt", "dd", "hr", "body", "header"}


class Node:
    def __init__(self, tag: str, attrs: dict, parent: "Node | None") -> None:
        self.tag, self.attrs, self.parent, self.children = tag, attrs, parent, []

    def text(self) -> str:
        return "".join(c if isinstance(c, str) else c.text() for c in self.children)


class Tree(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {}, None)
        self.cur = self.root
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "title":
            self._in_title = True
        if self.cur.tag == "p" and tag in BLOCK:   # a block element closes an open paragraph
            self.cur = self.cur.parent
        if tag == "li" and self.cur.tag == "li":
            self.cur = self.cur.parent
        node = Node(tag, a, self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, {k: (v or "") for k, v in attrs}, self.cur))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        self.cur.children.append(data)


def dropped(n: Node) -> bool:
    a = n.attrs
    if n.tag == "header" and find_all(n, "h1"):   # an article's own header holds its title
        return False
    return (n.tag in DROP or a.get("role", "").lower() in DROP_ROLE or a.get("aria-hidden") == "true"
            or "hidden" in a or any(DROP_CLASS.match(w) for w in (a.get("class", "") + " " + a.get("id", "")).split()
                                    if ":" not in w))


def find_all(n: Node, tag: str) -> list[Node]:
    out = []
    for c in n.children:
        if isinstance(c, Node):
            if c.tag == tag:
                out.append(c)
            out += find_all(c, tag)
    return out


def article(root: Node) -> Node:
    for tag in ("article", "main", "body"):
        found = find_all(root, tag)
        if found:
            return max(found, key=lambda n: len(n.text()))
    return root


def inline(n: Node | str) -> str:
    """The words of an inline run, with code in backticks."""
    if isinstance(n, str):
        return n
    if dropped(n) or n.tag in ("img",):
        return ""
    if n.tag == "br":
        return "\n"
    inner = "".join(inline(c) for c in n.children)
    if n.tag == "code" and inner.strip():
        return "`" + inner.strip() + "`"
    return inner


def squash(text: str) -> str:
    return re.sub(r"[ \t\r\f\v]*\n[ \t\r\f\v]*", "\n", re.sub(r"[ \t\r\f\v ]+", " ", text)).strip()


CODE_LABELS = {"plain text", "text", "python", "javascript", "typescript", "bash", "shell", "json", "yaml", "toml",
               "html", "css", "sql", "go", "rust", "java", "console", "code"}


def code_label(h: Node, text: str) -> bool:
    """A heading that only names a code block's language ("Plain text" above a copy button)."""
    if text.lower() not in CODE_LABELS:
        return False
    up = h.parent
    for _ in range(3):
        if up is None:
            return False
        if find_all(up, "pre"):
            return True
        up = up.parent
    return False


def pre_text(pre: Node) -> str:
    """A code block's text. A block drawn as one element per line, each led by its line number, is read
    line by line without the numbers."""
    rows = [c for c in pre.children if isinstance(c, Node) and c.tag in BLOCK]
    if not rows:
        return pre.text()
    lines = []
    for row in rows:
        parts = [c for c in row.children if not (isinstance(c, str) and not c.strip())]
        if parts and isinstance(parts[0], Node) and parts[0].tag == "span" and parts[0].text().strip().isdigit():
            parts = parts[1:]
        lines.append("".join(p if isinstance(p, str) else p.text() for p in parts))
    return "\n".join(lines)


def blocks(n: Node, out: list[str], depth: int = 0) -> None:
    """Append the Markdown blocks of n to out."""
    run: list = []

    def flush() -> None:
        text = squash("".join(inline(c) for c in run)).replace("\n", " ")
        if text:
            out.append(text)
        run.clear()

    for c in n.children:
        if isinstance(c, Node) and c.tag not in BLOCK and find_all(c, "pre"):   # <code><pre>...</pre></code>
            flush()
            blocks(c, out, depth)
            continue
        if isinstance(c, str) or (c.tag not in BLOCK and c.tag not in ("table", "dl")):
            if isinstance(c, Node) and dropped(c):
                continue
            run.append(c)
            continue
        flush()
        if dropped(c):
            continue
        t = c.tag
        if t in ("h1", "h2", "h3", "h4", "h5", "h6"):
            text = squash(inline(c)).replace("\n", " ")
            if text and not code_label(c, text):
                out.append("#" * int(t[1]) + " " + text)
        elif t == "pre":
            code = pre_text(c).strip("\n")
            lang = re.search(r"language-([\w+-]+)", " ".join(x.attrs.get("class", "") for x in [c] + find_all(c, "code")))
            out.append(f"```{lang.group(1) if lang else ''}\n{code.rstrip()}\n```")
        elif t in ("ul", "ol"):
            k = 0
            for li in (x for x in c.children if isinstance(x, Node) and x.tag == "li" and not dropped(x)):
                k += 1
                inner: list[str] = []
                blocks(li, inner, depth + 1)
                if not inner:
                    continue
                mark = f"{k}." if t == "ol" else "-"
                pad = "  " * depth
                first, rest = inner[0], inner[1:]
                out.append(pad + f"{mark} {first}" + "".join("\n" + pad + "  " + r.replace("\n", "\n" + pad + "  ")
                                                                for r in rest))
        elif t == "blockquote":
            inner = []
            blocks(c, inner, depth)
            if inner:
                out.append("\n".join("> " + line for b in inner for line in b.split("\n")))
        elif t == "table":
            rows = []
            for tr in find_all(c, "tr"):
                cells = [squash(inline(x)).replace("\n", " ").replace("|", "\\|")
                         for x in tr.children if isinstance(x, Node) and x.tag in ("td", "th")]
                if cells:
                    rows.append("| " + " | ".join(cells) + " |")
            if rows:
                width = rows[0].count(" | ") + 1
                out.append("\n".join([rows[0], "|" + "---|" * width] + rows[1:]))
        elif t == "hr":
            continue
        else:
            blocks(c, out, depth)
    flush()


def convert(html_text: str) -> str:
    p = Tree()
    p.feed(html_text)
    p.close()
    body: list[str] = []
    blocks(article(p.root), body)
    title = re.sub(r"\s+[|\\]\s+[^|\\]+$", "", squash(p.title).replace("\n", " "))   # without " | Site"
    first_h1 = next((b for b in body if b.startswith("# ")), None)
    if first_h1 is None and title:
        body.insert(0, f"# {title}")
    elif first_h1 is not None and body[0] != first_h1:
        body.remove(first_h1)
        body.insert(0, first_h1)
    return "\n\n".join(body).strip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages", type=Path, nargs="+")
    ap.add_argument("--out", type=Path, help="folder for the .md files (default: beside each page)")
    a = ap.parse_args()
    for page in a.pages:
        text = convert(page.read_text(encoding="utf-8", errors="replace"))
        dest = (a.out or page.parent) / (page.stem + ".md")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
        heads = sum(1 for line in text.splitlines() if line.startswith("#"))
        print(f"wrote {dest}: {len(text.split())} words, {heads} headings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
