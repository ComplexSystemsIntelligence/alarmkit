# Changelog


## Unreleased

Book and gallery reworked from the fundamentals (no change of the public API).

- Book: the tasks are framed by the ISA-18.2 / IEC 62682 lifecycle, EEMUA 191 and the levels of
  situation awareness; every chapter opens with a task card and closes with a section on choosing
  and reading the methods; every method has its mechanism, a hand-computed example, an algorithm
  box and a parameter box. New sections on the LSTM (embedding, gates, training, reading the
  results), sequence alignment, multi-temporal measures, the Page-Hinkley test and the limits of
  the methods.
- Gallery: all 37 examples are written as worked case studies with the question, the reading of
  every table and figure, and a take-away.
- Cross-links: every listing of the book links to its example in the gallery and in Colab, and
  every example links to the sections of the web book that explain it (`tools/link_examples.py`).
- `examples/08_prediction/plot_03_lstm.py`: belief of the network after every alarm.

## 1.0 (2026-12-12) — first release

* Data model: `AlarmLog` (annunciation intervals with priority, console, unit, acknowledgement, event kind; built from tables, DCS transition journals, process time series or sequences), `Episode` and `EpisodeSet`; master alarm database with audit; ISA-18.2 priority matrix; ISA-95 `PlantHierarchy`.
* Data: `PlantSimulator`, a reaction–separation–purification plant with 26 variables, 11 PI loops, 11 fault types, operating modes, setpoint changes, compressor surges, configurable nuisance alarms, state-based limits and an operator who acknowledges, shelves and acts; the anonymised alkylation-plant log; readers of the Tennessee Eastman, vinyl-acetate and SWaT alarm data.
* Performance: ISA-18.2 / EEMUA 191 load metrics per console, EEMUA performance levels, bad actors, priority distribution, the seven KPI categories of Dörgő et al. (2021), daily KPIs and before–after comparison.
* Nuisance alarms: chatter index and the modified chatter index, `ChatterFilter` (run-length), `DurationFilter`, delay-timer what-if analysis, fleeting, standing and stale alarms.
* Alarm design: FAR, MAR and expected detection delay with deadbands and delay-timers (Markov analysis), grid search of alarm settings, `AlarmLimitTree` (decision-tree alarm limits on max–min features), `PCAAlarm` (T² and Q), `ModeBasedLimits`.
* Correlation and causality: binary similarity measures with dilation, ASCM clustering, lagged correlation, `PropagationNetwork` with dependency, directionality, lift and centrality, transfer entropy with surrogate tests.
* Patterns: `MultiTemporalMiner` (B/D/O/E interval relations, anchor-based support and confidence), `HierarchicalTemporalMiner`, `SuppressionRules`, fault complexity, Re-Pair grammar compression and characteristic patterns.
* Floods: detection, Smith–Waterman and time-weighted alignment, `FloodClusterer` with cluster patterns, `FloodClassifier` with an open-set threshold, `EarlyFloodClassifier`.
* Prediction: `NextAlarmPredictor` (variable-order Markov), `ProgressionPredictor` (alignment to a compressed library), `AlarmForecaster` (risk of an alarm from process data), `LSTMSequenceClassifier` (embedding + LSTM in numpy, gradient-checked).
* Operator support: `AlarmFaultClassifier` for early fault isolation, `EmbeddingAnalysis`, operator process maps, `ActionRecommender`, rationalisation worksheet.
* Operation: `EpisodeSplit`, `time_split`, `ModelCard`, `save_model`/`load_model`, `KPIDriftMonitor` (Page–Hinkley), `OnlineAssistant`, benchmark suite; evidence-grounded situation context and prompts for any language model, with a ready connector for Claude.
* Scenario prediction: `predict_sequence` rolls any next-event model forward, `event_tree` builds the tree of probable continuations (Abonyi et al., 2021), `sequence_metrics` scores them.
* Operator displays (`alarmkit.hmi`): workflows per display, community coefficient and `DisplayDesigner` (Bántay & Abonyi, 2024).
* Log partition by frequent patterns with process-model metrics (Bántay & Abonyi, 2023); delay distributions of alarm transitions.
* `AlarmEmbedding` (context embedding of alarms), Granger causality of process variables, TF-IDF similarity of floods, signal filters for alarm design.
* The vinyl-acetate fault sequences of Dörgő, Pigler & Abonyi (2018) are bundled (`load_vam_sequences`) and the experiments of the paper are reproduced in the gallery.
* 37 gallery examples, Sphinx documentation, Colab notebooks and the companion book *Data-Driven Alarm Management in Python*.
