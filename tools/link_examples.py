"""Cross-link the example gallery with the book.

For every example script the book sections that use its listings
(``\\pysnippet``) or figures (``\\exf``) are collected, and an "In the book"
note with the section numbers, titles and links to the web edition is
written at the end of the docstring of the example. The folder headers of
the gallery get a pointer to their chapter. Run from the repository root
after the book has been compiled (the section numbers come from
``book/_build/main.aux``)::

    python tools/link_examples.py
"""
from __future__ import annotations

import re
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK = "https://complexsystemsintelligence.github.io/alarmkit/book/"
START = ".. admonition:: In the book"


def slug(text: str) -> str:                       # the rule of book/web/make_web.py
    text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return "-".join(text.split("-")[:5])


def labels() -> dict[str, tuple[str, str]]:
    out = {}
    aux = (ROOT / "book/_build/main.aux").read_text()
    for m in re.finditer(r"\\newlabel\{((?:ch|sec):[^}]+)\}\{\{([^}]*)\}\{[^}]*\}\{(.*?)\}\{(?:chapter|section)\.", aux):
        title = re.sub(r"\\[a-zA-Z]+\s*|[{}]", "", m.group(3)).strip()
        out[m.group(1)] = (m.group(2), title)
    return out


def usage(lab) -> tuple[dict, dict]:
    """script -> ordered {section label: None};  folder -> chapter label."""
    used: dict[str, OrderedDict] = {}
    chapter_of: dict[str, str] = {}
    for tex in sorted((ROOT / "book/chapters").glob("[01]*.tex")):
        chap = sec = None
        for line in tex.read_text().splitlines():
            m = re.search(r"\\chapter\{.*?\}\\label\{(ch:[^}]+)\}", line)
            if m:
                chap = sec = m.group(1)
            m = re.search(r"\\section\{.*?\}\\label\{(sec:[^}]+)\}", line)
            if m:
                sec = m.group(1)
            for m in re.finditer(r"\\pysnippet\{examples/([^}]+)\.py\}|\\exf(?:\[[^\]]*\])?\{([^}]+)_\d+\}|\\exlink\{([^}]+)\}", line):
                script = m.group(1) or m.group(2) or m.group(3)
                if sec and sec in lab:
                    used.setdefault(script, OrderedDict())[sec] = chap
                    chapter_of.setdefault(script.split("/")[0], chap)
    return used, chapter_of


def chapter_url(lab, chap: str) -> str:
    number, title = lab[chap]
    return f"{BOOK}{int(number):02d}-{slug(title)}.html"


def note(lab, sections: OrderedDict) -> str:
    items = []
    for sec, chap in sections.items():
        number, title = lab[sec]
        anchor = "" if sec.startswith("ch:") else "#sec-" + number.replace(".", "-")
        kind = "Chapter" if sec.startswith("ch:") else "Section"
        items.append(f"   * {kind} {number}, `{title} <{chapter_url(lab, chap)}{anchor}>`__")
    chap = next(iter(sections.values()))
    number, title = lab[chap]
    return "\n".join([START, "",
                      f"   The method, its parameters and the reading of the results are explained in Chapter {number},",
                      f"   *{title}*, of the `companion book <{BOOK}>`__:", ""] + items) + "\n"


def main() -> None:
    lab = labels()
    used, chapter_of = usage(lab)
    n = 0
    for path in sorted((ROOT / "examples").glob("*/plot_*.py")):
        key = f"{path.parent.name}/{path.stem}"
        text = path.read_text()
        m = re.match(r'"""\n(.*?)"""\n', text, re.S)
        if not m or key not in used:
            print("not linked:", key)
            continue
        doc = m.group(1).split(START)[0].rstrip("\n")
        path.write_text(f'"""\n{doc}\n\n{note(lab, used[key])}"""\n' + text[m.end():])
        n += 1
    for folder, chap in chapter_of.items():
        readme = ROOT / "examples" / folder / "README.rst"
        head = readme.read_text().split("\n\n")[0].rstrip("\n")
        number, title = lab[chap]
        readme.write_text(f"{head}\n\nThe examples of Chapter {number} of the book, `{title} <{chapter_url(lab, chap)}>`__. "
                          "Each example states its question, runs the method on the bundled data, and explains how to "
                          "read the result.\n")
    print(n, "examples linked to the book")


if __name__ == "__main__":
    main()
