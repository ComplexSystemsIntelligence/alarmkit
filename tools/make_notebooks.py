"""Build one Colab notebook per gallery section (= book chapter) from the example scripts.

Every script becomes a block of the notebook: its docstring a markdown cell, its
``# %%`` sections markdown and code cells. The ``# [snippet:...]`` markers used by
the book are removed. Run from the repository root:

    python tools/make_notebooks.py [--execute]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
OUT = ROOT / "notebooks"
REPO = "ComplexSystemsIntelligence/alarmkit"
MARK = re.compile(r"^\s*# \[/?snippet:[^\]]*\]\s*$")


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(text: str) -> dict:
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(keepends=True)}


def rst_title(text: str) -> tuple[str, str]:
    """Split an RST docstring into its title and body (title underline removed)."""
    lines = text.strip("\n").splitlines()
    if len(lines) >= 2 and set(lines[1].strip()) <= set("=-~") and lines[1].strip():
        return lines[0].strip(), "\n".join(lines[2:]).strip()
    return "", text.strip()


def script_cells(path: Path) -> list[dict]:
    src = path.read_text(encoding="utf-8")
    m = re.match(r'\s*"""(.*?)"""\n', src, re.S)
    doc, rest = (m.group(1), src[m.end():]) if m else ("", src)
    title, body = rst_title(doc)
    cells = [md(f"## {title}\n\n{body}" if title else body)]
    rest = "\n".join(line for line in rest.splitlines() if not MARK.match(line))
    for block in re.split(r"^# %%[^\n]*\n", rest, flags=re.M):
        lines = block.splitlines()
        comment = []
        while lines and (lines[0].startswith("#") or not lines[0].strip()):
            comment.append(lines.pop(0))
        text = "\n".join(c[2:] if c.startswith("# ") else c.lstrip("#") for c in comment).strip()
        if text:
            title2, body2 = rst_title(text)
            cells.append(md(f"### {title2}\n\n{body2}" if title2 else text))
        body_code = "\n".join(lines).strip()
        if body_code:
            cells.append(code(body_code))
    return cells


def notebook(section: Path) -> dict:
    readme = (section / "README.rst").read_text(encoding="utf-8")
    title, body = rst_title(readme)
    name = section.name
    badge = (f"[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
             f"(https://colab.research.google.com/github/{REPO}/blob/main/notebooks/{name}.ipynb)")
    cells = [md(f"# {title}\n\n{badge}\n\n{body}\n\nThe notebook collects the example scripts of this "
                f"chapter of the book *Data-Driven Alarm Management in Python*."),
             code("%pip install -q alarmkit\n%matplotlib inline")]
    for script in sorted(section.glob("plot_*.py")):
        cells += script_cells(script)
    return {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3"},
                                         "language_info": {"name": "python"},
                                         "colab": {"provenance": []}},
            "nbformat": 4, "nbformat_minor": 5}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--execute", action="store_true", help="execute the notebooks with nbconvert")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    for section in sorted(p for p in EXAMPLES.iterdir() if p.is_dir()):
        nb = notebook(section)
        path = OUT / f"{section.name}.ipynb"
        path.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(path.relative_to(ROOT), len(nb["cells"]), "cells")
        if args.execute:
            subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
                            "--inplace", str(path)], check=True)


if __name__ == "__main__":
    main()
