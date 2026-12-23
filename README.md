<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/alarmkit/main/docs/_static/banner.png" alt="alarmkit: data-driven alarm management in Python"></p>

# alarmkit: data-driven alarm management in Python

[![tests](https://github.com/ComplexSystemsIntelligence/alarmkit/actions/workflows/ci.yml/badge.svg)](https://github.com/ComplexSystemsIntelligence/alarmkit/actions/workflows/ci.yml)
[![docs](https://img.shields.io/badge/docs-gallery%20%2B%20API-285780)](https://complexsystemsintelligence.github.io/alarmkit)
[![book](https://img.shields.io/badge/book-PDF-D55E00)](https://complexsystemsintelligence.github.io/alarmkit/alarmkit-book.pdf)
[![PyPI](https://img.shields.io/pypi/v/alarmkit.svg)](https://pypi.org/project/alarmkit/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25150501.svg)](https://doi.org/10.5281/zenodo.25150501)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/ComplexSystemsIntelligence/alarmkit/blob/main/LICENSE)

**alarmkit** covers the alarm management lifecycle of ISA-18.2 / IEC 62682 with
data: it measures the performance of an alarm system, removes nuisance alarms,
designs informative alarms, finds correlated alarms and the paths along which
malfunctions spread, mines temporal patterns and suppression rules, detects and
classifies alarm floods, predicts alarms, isolates faults, learns from the actions
of the operators, and brings the resulting models into operation with time-aware
validation, model cards, drift monitoring, an online assistant and
evidence-grounded explanations by language models. Every model is a scikit-learn
estimator.

How does alarmkit compare with other packages for alarm management? See [choosing a package](https://complexsystemsintelligence.github.io/alarmkit/choosing.html).

The package collects the alarm-management research of the Complex Systems
Monitoring group of the University of Pannonia — in particular the PhD thesis of
Gyula Dörgő, *Machine learning techniques for alarm management* (2021), and the
process-mining, sequence-compression and display-design work of László Bántay (PhD thesis, 2025) — and places it
among the methods of the wider literature.

| Module | Contents |
|---|---|
| `alarmkit.log`, `alarmkit.config` | `AlarmLog`, `Episode`, `EpisodeSet`; master alarm database, ISA-18.2 priority matrix, ISA-95 `PlantHierarchy` |
| `alarmkit.datasets` | `PlantSimulator` (reaction–separation–purification plant, 11 faults, operating modes, operator), the alkylation-plant log, the vinyl-acetate fault sequences of the 2018 LSTM paper, readers of the Tennessee Eastman, vinyl-acetate and SWaT data |
| `alarmkit.kpi` | load metrics (ISA-18.2, EEMUA 191), bad actors, the seven KPI categories of Dörgő et al. (2021), before–after comparison |
| `alarmkit.preprocessing` | chatter index (classic and modified), `ChatterFilter`, `DurationFilter`, delay-timer what-if, standing/stale alarms, process-data features |
| `alarmkit.design` | FAR/MAR/EDD with deadbands and delay-timers (Markov analysis), `AlarmLimitTree`, `PCAAlarm`, `ModeBasedLimits` |
| `alarmkit.correlation`, `alarmkit.causality` | binary similarity measures, ASCM clustering, lagged correlation, `AlarmEmbedding`; `PropagationNetwork` (dependency, lift, PageRank), transfer entropy with surrogates, Granger causality |
| `alarmkit.patterns` | `MultiTemporalMiner`, `HierarchicalTemporalMiner`, `SuppressionRules`, Re-Pair grammar compression, pattern-based log partition |
| `alarmkit.floods` | flood detection, Smith–Waterman (and time-weighted) alignment, `FloodClusterer`, `FloodClassifier` (open set), `EarlyFloodClassifier` |
| `alarmkit.prediction` | `NextAlarmPredictor`, `ProgressionPredictor`, sequence roll-out and event trees, `AlarmForecaster`, `LSTMSequenceClassifier` (numpy) |
| `alarmkit.diagnosis`, `alarmkit.operator` | `AlarmFaultClassifier`, fault complexity and similarity, `EmbeddingAnalysis`; operator process maps, `ActionRecommender` |
| `alarmkit.hmi` | workflow–display analysis, community coefficient, `DisplayDesigner` (Bántay & Abonyi, 2024) |
| `alarmkit.rationalization`, `alarmkit.mlops` | rationalisation worksheet; `EpisodeSplit`, `ModelCard`, `KPIDriftMonitor`, `OnlineAssistant`, benchmark suite |
| `alarmkit.llm`, `alarmkit.viz` | evidence-grounded prompts and operator explanations (any LLM); timelines, EEMUA charts, heatmaps, networks, alignments |

## Installation

```bash
pip install alarmkit
```

Python ≥ 3.10; depends on numpy, scipy, pandas, scikit-learn, networkx and
matplotlib. `pip install "alarmkit[llm]"` adds the Anthropic SDK for the
optional explanations by Claude; `pip install "alarmkit[interop]"` adds spmviz
for the network-based visualisation of frequent alarm sequences.

## Quick start

```python
import alarmkit as ak

plant = ak.datasets.load_plant(days=28)                    # simulated plant: process data, alarm log, faults
log = plant.log
print(ak.kpi.load_metrics(log))                           # ISA-18.2 / EEMUA 191 load metrics
print(ak.kpi.top_bad_actors(log, 5))                      # the alarms to fix first

clean = ak.ChatterFilter().fit_transform(log)             # remove chattering annunciations
floods = ak.detect_floods(clean)                          # >= 10 alarms in 10 minutes
eps = ak.flood_episodes(clean, floods, label="fault_id", unique=True)
clf = ak.FloodClassifier(method="jaccard", n_neighbors=1).fit(eps, eps.labels)

rules = ak.SuppressionRules(min_confidence=0.8).fit(clean.alarms_only())
print(rules.report(clean).head())                         # which annunciations are predictable
```

Your own data: `ak.AlarmLog(df)` takes any table with an alarm (tag) column and a
start time, and optionally end times, priorities, consoles, units and event kinds
(alarms, operator actions, system events). `AlarmLog.from_transitions` builds it from
the raw ALM/RTN records of a DCS journal.

## Documentation, book and notebooks

* Documentation, gallery of 37 runnable examples and API reference:
  <https://complexsystemsintelligence.github.io/alarmkit>
* The companion book, *Data-Driven Alarm Management in Python: The alarmkit
  toolbox* (CC BY 4.0): [web edition](https://complexsystemsintelligence.github.io/alarmkit/book/),
  [PDF](https://complexsystemsintelligence.github.io/alarmkit/alarmkit-book.pdf),
  [EPUB](https://complexsystemsintelligence.github.io/alarmkit/alarmkit-book.epub)
* One Colab notebook per chapter of the book in [`notebooks/`](notebooks), for example
  [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/main/notebooks/02_kpi.ipynb)
  *Measuring alarm-system performance*.

## Safety note

alarmkit produces decision support. Suppression rules, new limits, delay-timers
and recommended actions change what the operator sees; they must pass the
management of change of the alarm system and be reviewed by the responsible
engineers before they are used in a plant. The package never alters an alarm log
in place and never applies a rule on its own.

## Citing

Please cite the toolbox together with the original publications of the methods
you use (see `CITATION.cff`; every docstring and every chapter of the book lists them):

> G. Dörgő, L. Bántay, J. Abonyi, *alarmkit: data-driven alarm management in Python*, version 1.0.2, 2026. https://doi.org/10.5281/zenodo.25150501
>
> G. Dörgő, *Machine learning techniques for alarm management*, PhD thesis, University of Pannonia, Veszprém, 2021.

## Acknowledgments

Developed at the University of Pannonia, Veszprém, by the
[Complex Systems Intelligence](https://complexsystemsintelligence.github.io) group
([abonyilab.com](https://www.abonyilab.com)). The research was supported by the
National Research, Development and Innovation Office of Hungary (NKFIH) through the
ADVANCED_26 project 157695.

## License

MIT for the software; CC BY 4.0 for the book.
