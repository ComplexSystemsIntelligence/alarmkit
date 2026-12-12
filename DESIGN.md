# alarmkit — design contract

`alarmkit` is the alarm-management member of the ComplexSystemsIntelligence
toolbox series (fuzzyclust, graphclust, nocad, spmviz, ...). It turns the alarm
and event (A&E) logs and the process data of an industrial plant into the
measurements, models and online aids that alarm management needs: performance
KPIs, nuisance-alarm reduction, alarm design, correlation and causality,
temporal patterns and suppression rules, alarm-flood analysis, prediction,
fault diagnosis, operator support and the MLOps loop around them.

This document is the single source of truth for scope, notation, API
conventions and code organisation. Every module, docstring, example and book
chapter follows it.

## 0. Sources that the package integrates

| Source | What it contributes | Module |
|---|---|---|
| Dörgő PhD thesis (2021), ch. 2; Dörgő et al., CHERD 2021 | seven categories of alarm-system metrics, quality vs. quantity, actionability, master-database deviations | `kpi`, `rationalization` |
| Dörgő, Palazoglu, Abonyi, PSEP 2021 (thesis ch. 3) | decision trees that place informative alarm limits; max–min window features; online fault identification | `design.AlarmLimitTree`, `preprocessing.MaxMinWindowFeatures` |
| Dörgő & Abonyi, IEEE Access 2018 (thesis ch. 4); Károly & Abonyi, SMC 2016 | multi-temporal sequences (equal, before, during, overlap), support, confidence, improvement, Bayes-type suppression rules | `patterns.MultiTemporalMiner`, `patterns.SuppressionRules` |
| Dörgő, Varga, Abonyi, IEEE Access 2018 (thesis ch. 5) | hierarchical (ISA-95) multi-temporal mining, dependency and directionality, propagation network, PageRank/betweenness, run-length based cleaning, modified chatter index | `patterns.HierarchicalTemporalMiner`, `causality`, `preprocessing.ChatterFilter` |
| Dörgő, Pigler, Abonyi, J. Chemometrics 2018 (thesis ch. 6); Dörgő & Abonyi, CACE 2019 | LSTM classifier of alarm sequences with an embedding layer; PCA of embeddings and activities; operation-strategy prediction | `prediction.LSTMSequenceClassifier`, `diagnosis.EmbeddingAnalysis` |
| Dörgő et al., CET 2018; Bántay, Dörgő, Abonyi, Complexity 2022 | process mining of alarms and operator actions | `operator` |
| Bántay, Sas, Dörgő, Abonyi, I&ECR 2023 | parameter-free sequence compression + alignment for alarm-progression prediction | `prediction.ProgressionPredictor`, `patterns.compress` |
| Bántay & Abonyi, PLOS ONE 2024 (spmviz) | the alkylation-plant alarm/action log; frequent-sequence networks (optional interop) | `datasets.load_alkylation`, `io.to_spmviz` |
| Varga, Szeifert, Abonyi, I&ECR 2010 | simulator-based safe operating regions, predictive alarms | `prediction.AlarmForecaster`, `datasets.PlantSimulator` |
| Kondaveeti et al. 2012/2013 | chatter index, high-density alarm plot (HDAP), alarm similarity colour map (ASCM) | `kpi`, `viz` |
| Adnan, Izadi, Chen 2011; Xu et al. 2012 | FAR, MAR, AAD/EDD of limits, deadbands and delay-timers by Markov chains | `design` |
| Yang et al. 2013; Hu et al. 2015 | binary similarity coefficients, correlation with occurrence delays | `correlation` |
| Hu et al. 2016 (binary transfer entropy) | causality from binary alarm data | `causality.transfer_entropy` |
| Cheng, Izadi, Chen 2013; Lai & Chen 2017 | Smith–Waterman alignment of alarm floods with time-distance weights, multiple alignment | `floods` |
| Hu, Chen, Shah 2018 | itemset mining in alarm floods | `floods.flood_itemsets` |
| Lucke et al. 2019; Manca & Fay 2021/2024 | alarm-flood classification, coactivation features, early and open-set classification; TEP alarm benchmark | `floods.FloodClassifier`, `datasets.load_tep_alarms` |
| Strem et al. 2025 (APT); Parvez 2023 | early alarm prediction from events + signals; association rules in floods | `prediction` (multimodal features) |
| ISA-18.2-2016, IEC 62682, EEMUA 191 | lifecycle, KPI targets, flood definition, priority distribution, shelving | `kpi`, `rationalization` |
| LLM decision support (2024–2026) | evidence-grounded operator explanations, provider-agnostic | `llm` |

## 1. Notation (docstrings, Sphinx and the book)

| Symbol | Meaning | Code name |
|---|---|---|
| $\mathcal{T}$ | set of alarm tags (process variables or devices) | `log.tags` |
| $s=\langle v,a\rangle$ | alarm *state*: tag $v$ with condition $a\in\{\text{LL},\text{LO},\text{HI},\text{HH},\dots\}$ | `alarm` column, e.g. `"TI101.HI"` |
| $\mathcal{S}$ | alphabet of states (alarms, warnings, operator actions) | `log.alarms` |
| $e=\langle s,t^{s},t^{e}\rangle$ | event (annunciation): state, activation time, return-to-normal time | one row of `AlarmLog` |
| $\mathcal{L}=\{e_1,\dots,e_N\}$ | alarm and event log ordered by $t^{s}$ | `AlarmLog` |
| $d(e)=t^{e}-t^{s}$ | duration of an annunciation | `log.durations()` |
| $r$ | run length: time between two consecutive activations of the same alarm | `run_lengths` |
| $\psi_\tau$ | (modified) chatter index ignoring run lengths longer than $\tau$ | `chatter_index(tau=...)` |
| $\mathcal{E}=(e_{j_1},\dots,e_{j_m})$ | episode: a trace (gap-segmented) or an alarm flood | `Episode`, `EpisodeSet` |
| $R\in\{E,B,D,O\}$ | temporal predicate: equal, before, during, overlap | `"E"`, `"B"`, `"D"`, `"O"` |
| $w$ | time window of the *before* predicate | `window` |
| $\Phi_k=s_0\overset{R_1}{\Rightarrow}s_1\cdots\overset{R_k}{\Rightarrow}s_k$ | $k$-length multi-temporal pattern | `TemporalPattern` |
| $\operatorname{supp}(\Phi)$, $\operatorname{support}(\Phi)=\operatorname{supp}(\Phi)/\lvert E\rvert$ | absolute and normalised support ($\lvert E\rvert$: count of the most frequent state) | `count`, `support` |
| $\operatorname{conf}(\Phi_k)$ | confidence of the sequence (thesis eq. 4.5) | `confidence` |
| $P(s_k\mid\Phi_{k-1})$ | transition confidence | `transition_confidence` |
| $\operatorname{imp}(\Phi_k)$ | improvement (lift of the last transition) | `improvement` |
| $\delta(s_0,s_1)$, $\rho(s_0,s_1)$ | dependency (process mining) and directionality | `dependency`, `directionality` |
| $\mathbf{X}\in\mathbb{R}^{n\times m}$ | process data, $n$ samples, $m$ variables | `X` |
| $x_{\mathrm{tp}}$ | trip point (alarm limit) | `limit` |
| FAR, MAR, AAD/EDD | false and missed alarm rate, average/expected detection delay | `far`, `mar`, `edd` |
| $\mathbf{B}\in\{0,1\}^{T\times\lvert\mathcal{S}\rvert}$ | binary (activation or active-state) matrix on a time grid | `log.to_binary(...)` |
| $\mathbf{W}\in\mathbb{R}^{\lvert\mathcal{S}\rvert\times n_e}$ | embedding matrix of the LSTM classifier | `embedding_` |

Times are `pandas.Timestamp`; durations and windows are `pandas.Timedelta`
or strings understood by pandas (`"10min"`, `"60s"`). Integer seconds are
accepted everywhere a window is expected.

## 2. Data model

* `AlarmLog` wraps a pandas DataFrame with the canonical columns
  `alarm` (state id), `tag`, `condition`, `start`, `end`, `priority`, `kind`
  (`"alarm"`, `"warning"`, `"action"`, `"event"`), and optional `ack`,
  `unit`, `area`, `console`, `trace`, `fault`, `shelved`, `suppressed`.
  Missing `end` means unknown (instantaneous events or still active).
  Constructors: `AlarmLog(df, **column_map)`, `AlarmLog.from_transitions`
  (DCS exports with ALM/RTN/ACK rows), `AlarmLog.from_timeseries` (limits +
  deadband + delay-timers applied to process data), `AlarmLog.from_sequences`.
  Every method returns a new object; no method mutates its input.
* `MasterAlarmDatabase` (alarm philosophy / rationalization records): one row
  per alarm with limit, deadband, delays, priority, consequence, corrective
  action, allowable response time. It generates alarms from process data
  (`.apply(X)`) and audits a running configuration (`.audit(dcs)`).
* `PlantHierarchy` maps tags to ISA-95 levels (area → production unit → unit →
  tag) and rolls states up to any level.
* `EpisodeSet` holds traces or floods: sequences of states with times,
  optional labels (fault, flood class). It is the input of sequence miners,
  flood analysis, predictors and classifiers.

## 3. API conventions (scikit-learn)

* Estimators follow the scikit-learn contract: parameters only in `__init__`,
  learned attributes end with `_`, `fit` returns `self`, `get_params` /
  `set_params` work, `clone` works, they compose in `Pipeline` and
  `GridSearchCV`.
* Transformers of logs (`ChatterFilter`, `DurationFilter`, `DelayTimerFilter`,
  `FloodSegmenter`, `TraceSegmenter`) take and return `AlarmLog` objects;
  vectorizers (`BagOfAlarms`, `SequenceVectorizer`, `EpisodeFeatures`,
  `FirstAlarmsEncoder`) take an `EpisodeSet` or a list of sequences and return
  numpy arrays, so that any scikit-learn model can follow them.
* Process-data estimators (`AlarmLimitTree`, `PCAAlarm`, `ModeBasedLimits`,
  `AlarmForecaster`) take $\mathbf{X}$ as an array or DataFrame.
* Sequence estimators (`NextAlarmPredictor`, `ProgressionPredictor`,
  `LSTMSequenceClassifier`, `FloodClassifier`) take lists of token sequences
  (or an `EpisodeSet`) and expose `predict`, `predict_proba`, `score`.
* Results of mining and KPI functions are pandas DataFrames with documented
  columns; plotting functions take results and return the matplotlib `Axes`.
* Randomness: `random_state` everywhere; simulators are deterministic for a
  given seed.
* Dependencies: numpy, scipy, pandas, scikit-learn, networkx, matplotlib.
  The LSTM is implemented in numpy (no deep-learning framework needed);
  optional extras: `plotly` (interactive sunburst), `spmviz` (interop).

## 4. Package layout

```
src/alarmkit/
  log.py             AlarmLog, EpisodeSet, Episode
  config.py          MasterAlarmDatabase, PlantHierarchy, priority matrix
  datasets/          PlantSimulator, make_alarm_log, load_alkylation, TEP/VAM/SWaT readers
  kpi.py             load, diagnostic, deployment, scaling, audit, design, operator metrics; KPIReport
  preprocessing.py   log filters, segmenters, vectorizers, window features
  design.py          FAR/MAR/EDD, Markov deadband/delay design, AlarmLimitTree, PCAAlarm, ModeBasedLimits
  correlation.py     binary similarity, lagged correlation, ASCM ordering, AlarmClusterer, first-out alarms
  causality.py       binary transfer entropy, dependency/directionality, PropagationNetwork
  patterns.py        MultiTemporalMiner, HierarchicalTemporalMiner, SuppressionRules, compress, n-gram counts
  floods.py          flood detection, alignment (SW, time-weighted), similarity, clustering, classification, itemsets
  prediction.py      NextAlarmPredictor, ProgressionPredictor, AlarmForecaster, LSTMSequenceClassifier
  diagnosis.py       AlarmFaultClassifier, fault similarity/complexity, EmbeddingAnalysis
  operator.py        actionability, response, alarm–action process maps, ActionRecommender
  rationalization.py worksheet, before/after comparison, MAD audit
  mlops.py           EpisodeSplit, model cards, save/load, KPIDriftMonitor, OnlineAssistant, benchmark
  llm.py             evidence-grounded prompts, OperatorAssistant (provider-agnostic)
  viz.py             all static figures (matplotlib)
```

## 5. Benchmarks and examples

* `PlantSimulator` (Python, no MATLAB): a reactor–separator–recycle flowsheet
  with ~30 measured variables, PI loops, operating modes, eleven fault types
  (stuck valves, feed losses, fouling, sensor bias, pump trips), alarm
  generation with limits/deadbands/delays, chattering and stale artefacts, and
  an operator model that acknowledges, acts and shelves. Every event carries the
  ground-truth fault, so all supervised tasks can be scored.
* `load_alkylation()`: the anonymised alarm and operator-action log of the HF
  alkylation plant (28,536 events, 3,956 traces) published with Bántay &
  Abonyi (2024); bundled from spmviz (MIT).
* Readers for public benchmarks that cannot be redistributed: TEP alarm
  management dataset (Manca, IEEE DataPort, doi:10.21227/326k-qr90), VAM alarm
  flood sequences (Chen & Hu, doi:10.21227/031m-r471), SWaT (iTrust).
* `mlops.benchmark` runs the standard task suite (KPIs, chatter reduction,
  suppression, flood classification, next-alarm and fault prediction) on a
  dataset and returns one table.

Examples live in `examples/<section>/plot_*.py` (sphinx-gallery), carry
`# [snippet:name]` markers, and generate every figure of the book through
`book/build_figures.py`.

## 6. Book

*Data-Driven Alarm Management in Python — The alarmkit toolbox*
(Gyula Dörgő, László Bántay, János Abonyi). LaTeX, the house style of the
series (Libertinus, Raleway, IBM Plex Mono, Okabe–Ito colours), CC BY 4.0.
Chapters follow the alarm-management lifecycle:

1. Alarm management as a data problem (roadmap)
2. Alarm data: logs, master database, hierarchy, benchmarks
3. Measuring alarm-system performance
4. Nuisance alarms: chattering, fleeting and stale alarms
5. Designing informative alarms
6. Correlated alarms, causality and propagation
7. Temporal patterns and suppression rules
8. Alarm floods
9. Predicting alarms
10. Diagnosing faults and supporting the operator
11. From analysis to operation: pipelines, monitoring and assistants

Appendices: API reference, example index, benchmark tables.

## Additions after the second literature pass (2026-12-12)

| Source | What was added |
|---|---|
| Dörgő, Pigler & Abonyi, J. Chemometrics 2018 (+ `abonyilab/understanding_RNN`) | bundled VAM fault sequences (`load_vam_sequences`), reproduction example |
| Dörgő & Abonyi, Comput. Chem. Eng. 2019; Abonyi, Károly & Dörgő, Complexity 2021 | `predict_sequence`, `event_tree`, `sequence_metrics`, `plot_event_tree` |
| Bántay & Abonyi, EAAI 2023 | `partition_log`, `process_model_metrics` |
| Bántay & Abonyi, Applied Sciences 2024; Bántay, PhD thesis 2025 | `alarmkit.hmi`: `workflow_displays`, `display_coefficient`, `DisplayDesigner` |
| Dörgő & Abonyi, IEEE Access 2018 | `transition_times` (delay distributions, rule time-outs) |
| wider literature | `AlarmEmbedding` (Cai et al. 2019), `granger_causality` (Yang et al. 2014), TF-IDF flood similarity (Ahmed et al. 2013), `filter_signal` (Izadi et al. 2009) |

Deliberately not implemented (cited in the book as outside the scope): encoder–decoder and transformer
sequence models (need a deep-learning framework), convolutional-kernel flood classifiers (CASIM),
GoKrimp compression (replaced by Re-Pair and run-length compression), generalised n-out-of-m delay
timers, Bayesian-network root-cause analysis.
