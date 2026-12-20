"""Sphinx configuration of the alarmkit documentation."""

import os
import sys
from datetime import date

sys.path.insert(0, os.path.abspath("../src"))

import alarmkit  # noqa: E402

project = "alarmkit"
author = "Gyula Dörgő, László Bántay, János Abonyi"
copyright = f"{date.today().year}, {author}"
release = alarmkit.__version__
version = release

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.intersphinx",
    "sphinx.ext.mathjax",
    "sphinx.ext.viewcode",
    "numpydoc",
    "sphinx_gallery.gen_gallery",
    "sphinx_copybutton",
    "sphinx_design",
    "myst_parser",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "_gallery_src", "Thumbs.db", ".DS_Store"]
source_suffix = {".rst": "restructuredtext", ".md": "markdown"}

# --- autodoc / autosummary / numpydoc -------------------------------------
autosummary_generate = True
autodoc_default_options = {"members": True, "inherited-members": False, "show-inheritance": True}
autodoc_typehints = "none"
numpydoc_show_class_members = False
numpydoc_class_members_toctree = False
numpydoc_xref_param_type = True

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable/", None),
    "scipy": ("https://docs.scipy.org/doc/scipy/", None),
    "networkx": ("https://networkx.org/documentation/stable/", None),
    "pandas": ("https://pandas.pydata.org/docs/", None),
    "matplotlib": ("https://matplotlib.org/stable/", None),
    "sklearn": ("https://scikit-learn.org/stable/", None),
}

# --- sphinx-gallery ---------------------------------------------------------
# The example scripts carry "# [snippet:name]" / "# [/snippet:name]" markers from
# which the book extracts its code listings. The gallery is built from a copy
# without these lines, so they show up neither as text nor in the code blocks.
import re  # noqa: E402
import shutil  # noqa: E402

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.join(_HERE, "..", "examples")
_GAL = os.path.join(_HERE, "_gallery_src")
_MARK = re.compile(r"^\s*# \[/?snippet:[^\]]*\]\s*\n", re.M)
shutil.rmtree(_GAL, ignore_errors=True)
shutil.copytree(_SRC, _GAL)
for _root, _dirs, _files in os.walk(_GAL):
    for _f in _files:
        if _f.endswith(".py"):
            _p = os.path.join(_root, _f)
            with open(_p, encoding="utf-8") as _fh:
                _text = _fh.read()
            with open(_p, "w", encoding="utf-8") as _fh:
                _fh.write(_MARK.sub("", _text))

sphinx_gallery_conf = {
    "examples_dirs": "_gallery_src",
    "gallery_dirs": "auto_examples",
    "filename_pattern": r"/plot_",
    "within_subsection_order": "FileNameSortKey",
    "subsection_order": "ExplicitOrder",
    "download_all_examples": True,
    "remove_config_comments": True,
    "matplotlib_animations": False,
    "image_scrapers": ("matplotlib",),
    "capture_repr": ("_repr_html_", "__repr__"),
    "reference_url": {"alarmkit": None},
    "backreferences_dir": os.path.join("api", "generated"),
    "doc_module": ("alarmkit",),
    "inspect_global_variables": False,
    "binder": {
        "org": "ComplexSystemsIntelligence",
        "repo": "alarmkit",
        "branch": "main",
        "binderhub_url": "https://mybinder.org",
        "dependencies": "../binder/requirements.txt",
        "notebooks_dir": "notebooks",
        "use_jupyter_lab": True,
    },
    "promote_jupyter_magic": True,
    "first_notebook_cell": "%pip install -q alarmkit",
    "default_thumb_file": os.path.join(os.path.dirname(__file__), "_static", "logo.png"),
}
from sphinx_gallery.sorting import ExplicitOrder  # noqa: E402

sphinx_gallery_conf["subsection_order"] = ExplicitOrder(
    [
        "_gallery_src/01_data",
        "_gallery_src/02_kpi",
        "_gallery_src/03_nuisance",
        "_gallery_src/04_design",
        "_gallery_src/05_correlation",
        "_gallery_src/06_patterns",
        "_gallery_src/07_floods",
        "_gallery_src/08_prediction",
        "_gallery_src/09_operator",
        "_gallery_src/10_operation",
    ]
)

# --- HTML -------------------------------------------------------------------
html_theme = "pydata_sphinx_theme"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
# program links (Colab, Binder, downloads, GitHub sources) and external links open in a new tab
html_js_files = ["new-tab.js"]
html_logo = "_static/logo.svg"
html_favicon = "_static/favicon.png"
html_title = "alarmkit"
html_theme_options = {
    "github_url": "https://github.com/ComplexSystemsIntelligence/alarmkit",
    "logo": {"text": "alarmkit"},
    # common link of the ComplexSystemsIntelligence open-textbook series
    "external_links": [
        {"name": "All textbooks", "url": "https://complexsystemsintelligence.github.io/#textbooks"},
    ],
    "navbar_end": ["theme-switcher", "navbar-icon-links"],
    "show_toc_level": 2,
    "navigation_with_keys": False,
    "secondary_sidebar_items": ["page-toc", "sourcelink"],
    "footer_start": ["copyright"],
    "footer_end": ["sphinx-version"],
}
html_context = {"github_user": "ComplexSystemsIntelligence", "github_repo": "alarmkit", "github_version": "main", "doc_path": "docs"}
mathjax3_config = {"tex": {"macros": {"bm": ["\\boldsymbol{#1}", 1]}}}

# GoatCounter page-view counter (added by add_goatcounter.py)
html_js_files = list(globals().get("html_js_files", [])) + [
    ("https://gc.zgo.at/count.js", {"async": "async", "data-goatcounter": "https://complexsystemsintelligence.goatcounter.com/count"}),
]

# --- search and AI-assistant metadata (docs/_ext/csi_seo.py) -----------------
import os as _os  # noqa: E402
import sys as _sys  # noqa: E402

_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "_ext"))
extensions = list(extensions) + ["csi_seo"]
