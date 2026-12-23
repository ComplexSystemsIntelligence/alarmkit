> alarmkit requires Python 3.10 or newer and depends on NumPy, SciPy, pandas, scikit-learn, NetworkX and matplotlib.

Source: https://complexsystemsintelligence.github.io/alarmkit/installation.html

# Installation

`alarmkit` requires Python 3.10 or newer and depends on NumPy, SciPy, pandas, scikit-learn, NetworkX and matplotlib.

```bash
pip install alarmkit

```

## Optional extras

```bash
pip install "alarmkit[llm]"       # Anthropic SDK for explanations by Claude
pip install "alarmkit[interop]"   # spmviz and openpyxl
pip install "alarmkit[dev]"       # documentation, tests, ruff, build and twine

```

The connector to Claude reads the API key from the `ANTHROPIC_API_KEY` environment variable (in Colab: a secret exported to the environment); the package never stores or prints it. Any other model can be used through a function that takes a prompt and returns the answer.

## From source

```bash
git clone https://github.com/ComplexSystemsIntelligence/alarmkit.git
cd alarmkit
pip install -e ".[dev]"
pytest

```

## Building the documentation, the notebooks and the book

```bash
python docs/build_api_pages.py
sphinx-build -b html docs docs/_build/html      # executes every gallery example
python tools/make_notebooks.py                  # Colab notebooks, one per book chapter
book/build.sh                                   # needs TeX Live with latexmk, biber and
                                                # the raleway, plex and libertinus packages

```
