# B The example gallery

> Every method of the toolbox has at least one runnable example script. The scripts load or simulate their own data and produce the gallery of the online documentation, the Jupyter notebooks and every computed figure and code…

Source: https://complexsystemsintelligence.github.io/alarmkit/book/b-the-example-gallery.html

## Appendix B
The example gallery

Every method of the toolbox has at least one runnable example script. The scripts load or simulate their own data and produce the gallery of the online documentation, the Jupyter notebooks and every computed figure and code listing of this book. The tables list them by folder of examples/, with the first figure of the book that each script produced.

### B.1 Alarm data

Folder examples/01_data/. The methods are described in chapter [2](https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html#alarm-data-logs-configuration-hierarchy-and-benchmarks).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_alarm_log.py | The alarm log | [2.2](https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html#a-small-alarm-log-as-a-timeline) |
|  |  |  |
| plot_02_plant_simulator.py | The benchmark plant | [2.3](https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html#a-fault-of-the-benchmark-plant) |
|  |  |  |
|  |

### B.2 Measuring alarm-system performance

Folder examples/02_kpi/. The methods are described in chapter [3](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#measuring-alarmsystem-performance).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_load_metrics.py | Is the operator overloaded? Load metrics and the EEMUA chart | [3.1](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#alarm-rate-of-the-two-consoles) |
|  |  |  |
| plot_02_bad_actors.py | Which alarms cause the load? Bad actors, HDAP and priorities | [3.3](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#bad-actors-of-the-benchmark-plant) |
|  |  |  |
| plot_03_quality_vs_quantity.py | Quality versus quantity: a rationalisation that the alarm rate does not see | [3.6](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#before-and-after-rationalisation) |
|  |  |  |
| plot_04_alkylation.py | A real plant: load and actionability of the alkylation unit | [3.5](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#load-and-bad-actors-of-the-alkylation-plant) |
|  |  |  |
|  |

### B.3 Nuisance alarms

Folder examples/03_nuisance/. The methods are described in chapter [4](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#nuisance-alarms-chattering-fleeting-and-standing).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_chatter_index.py | Chattering alarms: the chatter index and run-length based cleaning | [4.1](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#runlength-distributions) |
|  |  |  |
| plot_02_delays_and_durations.py | Fleeting and standing alarms, and what delay-timers would have done | [4.3](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#what-delaytimers-would-have-removed) |
|  |  |  |
|  |

### B.4 Designing informative alarms

Folder examples/04_design/. The methods are described in chapter [5](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#designing-informative-alarms).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_far_mar.py | Where to put a limit: false alarms, missed alarms and detection delay | [5.1](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#far-mar-and-the-roc-curve-of-an-alarm) |
|  |  |  |
| plot_02_decision_tree_limits.py | Limits that identify faults: alarm design with a decision tree | [5.3](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#the-alarmdesign-tree) |
|  |  |  |
| plot_03_multivariate_and_modes.py | Beyond single limits: multivariate alarms and mode-based limits | [5.5](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#pcabased-multivariate-alarms) |
|  |  |  |
|  |

### B.5 Correlation, causality and propagation

Folder examples/05_correlation/. The methods are described in chapter [6](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#finding-related-alarms-and-the-paths-of-propagation).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_similarity_map.py | Which alarms belong together? Similarity maps, clusters and embeddings | [6.1](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#alarm-similarity-colour-map) |
|  |  |  |
| plot_02_propagation.py | Where do disturbances travel? The propagation network of production units | [6.2](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#propagation-network-of-production-units) |
|  |  |  |
| plot_03_transfer_entropy.py | Cause or coincidence? Transfer entropy and Granger causality | [6.3](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#transfer-entropy-between-alarms) |
|  |  |  |
|  |

### B.6 Temporal patterns and suppression

Folder examples/06_patterns/. The methods are described in chapter [7](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#mining-temporal-patterns-and-suppressing-predictable-alarms).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_multitemporal.py | What follows what, and how? Multi-temporal sequences | [7.2](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#the-example-database) |
|  |  |  |
| plot_02_fault_characterization.py | What does each fault do to the alarm system? | [7.4](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#complexity-and-similarity-of-faults) |
|  |  |  |
| plot_03_suppression_rules.py | Which alarms can be predicted, and safely suppressed? | [7.5](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#suppressible-annunciations) |
|  |  |  |
| plot_04_hierarchical.py | From areas to alarms: mining along the plant hierarchy | [7.7](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#hierarchical-patterns) |
|  |  |  |
| plot_05_compression.py | Finding recurring patterns by compression | [7.8](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#characteristic-patterns-of-the-alkylation-plant) |
|  |  |  |
| plot_06_log_partition.py | One readable process model per scenario | [7.9](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#process-models-of-the-whole-log-and-of-its-sublogs) |
|  |  |  |
|  |

### B.7 Alarm floods

Folder examples/07_floods/. The methods are described in chapter [8](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#detecting-comparing-and-classifying-alarm-floods).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_flood_detection.py | When was the operator flooded, and are two floods the same? | [8.1](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#alarm-floods-in-three-days) |
|  |  |  |
| plot_02_flood_clustering.py | Which floods keep coming back? Clustering floods into types | [8.3](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#clustering-of-floods) |
|  |  |  |
| plot_03_flood_classification.py | What is this flood? Early and open-set classification | [8.4](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#early-classification-of-floods) |
|  |  |  |
|  |

### B.8 Predicting alarms

Folder examples/08_prediction/. The methods are described in chapter [9](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#predicting-alarms).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_next_alarm.py | What comes next? Predicting the next event of a sequence | [9.1](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#nextevent-prediction) |
|  |  |  |
| plot_02_predictive_alarms.py | Can an alarm be announced before it is raised? | [9.3](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#predicted-alarm-risk) |
|  |  |  |
| plot_03_lstm.py | A recurrent network that reads alarm sequences | [9.5](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#training-and-evaluation-of-the-lstm) |
|  |  |  |
| plot_04_vam_benchmark.py | The recurrent network on its original benchmark | [9.7](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#the-vinylacetate-benchmark) |
|  |  |  |
| plot_05_event_tree.py | From the next event to scenarios: roll-outs and event trees | [9.2](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#event-tree-after-an-alarm) |
|  |  |  |
|  |

### B.9 Diagnosis and the operator

Folder examples/09_operator/. The methods are described in chapter [10](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#supporting-the-operator).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_embedding.py | What did the recurrent network learn about the alarms? | [10.2](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#embedding-of-alarms-and-activities-of-the-lstm) |
|  |  |  |
| plot_02_early_isolation.py | How early can a fault be named? | [10.1](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#fault-isolation-from-the-first-alarms) |
|  |  |  |
| plot_03_operator_actions.py | What do the operators do when an alarm comes? | [10.4](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#alarms-and-the-actions-that-answer-them) |
|  |  |  |
| plot_04_rationalization.py | Where should the rationalisation team start? | [10.6](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#review-order-of-the-alarms) |
|  |  |  |
| plot_05_display_design.py | Do the displays fit the scenarios? | [10.5](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#transitions-within-and-between-displays) |
|  |  |  |
|  |

### B.10 From analysis to operation

Folder examples/10_operation/. The methods are described in chapter [11](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#bringing-alarm-analytics-into-operation).



|  |
|---|
| Script | Topic | Figure |
|  |
|  |  |  |
| plot_01_drift.py | Has the alarm system changed? Detecting drift in daily KPIs | [11.1](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#drift-of-daily-alarm-kpis) |
|  |  |  |
| plot_02_online_assistant.py | All models together: an online assistant and its explanations | [11.3](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#the-assistant-during-a-flood) |
|  |  |  |
| plot_03_benchmark.py | How good is a method, and how sure are we? A benchmark and model cards | [11.4](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#benchmark-results) |
|  |  |  |
| plot_04_pipeline.py | From the log to a saved model: pipelines, honest validation, hand-over | [11.2](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#the-kpi-dashboard) |
|  |  |  |
|  |
