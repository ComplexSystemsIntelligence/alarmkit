# A API reference

> The public objects of the package, module by module, with their call signatures and the first sentence of their documentation.

Source: https://complexsystemsintelligence.github.io/alarmkit/book/a-api-reference.html

## Appendix A
API reference

The public objects of the package, module by module, with their call signatures and the first sentence of their documentation. The complete reference with all parameters, attributes and examples is part of the online documentation.

### A.1 Alarm logs and episodes: alarmkit.log



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| AlarmLog class | An alarm and event (A&E) log. |
|  |  |
| Episode class | A trace or an alarm flood: states with activation (and end) times. |
|  |  |
| EpisodeSet class | A collection of Episode objects (traces, floods, fault scenarios). |
|  |  |
| to_timedelta function | Convert a window specification to a pandas.Timedelta. |
|  |  |
| CANONICAL_COLUMNS constant |  |
|  |  |
|  |

### A.2 Master alarm database and plant hierarchy: alarmkit.config



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| MasterAlarmDatabase class | Rationalised alarm definitions (the alarm philosophy in table form). |
|  |  |
| PlantHierarchy class | ISA-95 style hierarchy of the plant (area→production unit→unit→tag). |
|  |  |
| priority_from_matrix function | Priority from consequence severity and allowable response time. |
|  |  |
| ISA_PRIORITY_MATRIX constant |  |
|  |  |
|  |

### A.3 Benchmark data: alarmkit.datasets



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| PlantSimulator class | Reaction–separation–purification plant with alarms and an operator model. |
|  |  |
| SimulationResult class | Output of PlantSimulator.run. |
|  |  |
| PLANT_FAULTS constant |  |
|  |  |
| PLANT_VARIABLES constant |  |
|  |  |
| load_alkylation function | Alarm and operator-action log of an industrial HF alkylation plant. |
|  |  |
| load_tep_alarms function | Read the Tennessee-Eastman-Process alarm management dataset. |
|  |  |
| load_vam_floods function | Read the VAM alarm-flood sequence dataset (Chen & Hu, IEEE DataPort, doi:10.21227/031m-r471). |
|  |  |
| load_swat function | Read the SWaT testbed data and turn it into an alarm log (thesis, ch. |
|  |  |
| make_alarm_sequences function | Labelled alarm sequences from fault templates (quick tests and didactic examples). |
|  |  |
| load_plant function | Simulate (and cache) the benchmark plant of PlantSimulator. |
|  |  |
| load_vam_sequences function | Alarm sequences of the vinyl-acetate benchmark of Dörgő, Pigler & Abonyi (J. |
|  |  |
|  |

### A.4 Performance metrics: alarmkit.kpi



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| annunciated function | Alarms that reached the operator: alarms and warnings that were not shelved or suppressed. |
|  |  |
| alarm_rate function | Annunciated alarms per time bin (per column value with by, e.g. |
|  |  |
| load_metrics function | Load-based metrics of ISA-18.2 / EEMUA 191. |
|  |  |
| top_bad_actors function | The most frequent annunciated alarms with their share of the total load. |
|  |  |
| priority_distribution function | Share of annunciated alarms by priority (target≈80/15/5 % low/medium/high). |
|  |  |
| run_lengths function | Run lengths (s) per alarm: times between consecutive activations of the same state. |
|  |  |
| chatter_index function | Chatter indexψof each alarm (Kondaveeti et al., 2013; thesis app. |
|  |  |
| chattering_alarms function | Alarms whose chatter index exceeds cutoff (default 3 alarms/min). |
|  |  |
| fleeting_alarms function | Share of annunciations shorter than max_duration seconds, per alarm. |
|  |  |
| stale_alarms function | Annunciations that stayed active longer than threshold (default 24 h). |
|  |  |
| standing_alarms function | Number of alarms standing (active) in each bin — the operator’s background load. |
|  |  |
| duration_statistics function | Distribution summary of annunciation durations (s): quantiles and share below 10/60/200 s. |
|  |  |
| eemua_level function | Performance level of an alarm system on the EEMUA 191 chart. |
|  |  |
| EEMUA_LEVELS constant |  |
|  |  |
| ISA_TARGETS constant |  |
|  |  |
| isa_benchmark function | Compare the log with the ISA-18.2 performance targets. |
|  |  |
| KPIReport class | All seven categories of alarm-system metrics for one log. |
|  |  |
| daily_kpis function | Load and diagnostic KPIs per day (or other period): the input of drift monitoring. |
|  |  |
| alarms_per_window function | Number of annunciated alarms in the trailing window at each activation. |
|  |  |
|  |

### A.5 Cleaning and features: alarmkit.preprocessing



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| ChatterFilter class | Remove chattering annunciations. |
|  |  |
| DurationFilter class | Drop fleeting and long-standing annunciations (thesis, ch. |
|  |  |
| DelayTimerFilter class | Apply on- and off-delay timers to a recorded log (what-if analysis). |
|  |  |
| TraceSegmenter class | Add a trace column: event chains separated by quiet periods longer than gap. |
|  |  |
| FloodSegmenter class | Add a flood column with the index of the alarm flood (NaN outside floods). |
|  |  |
| Deduplicator class | Remove repeated activations of the same alarm within window seconds. |
|  |  |
| BagOfAlarms class | Counts (or presence) of states in each episode — the "fingerprint" of a fault. |
|  |  |
| SequenceVectorizer class | n-grams of consecutive states (order-aware fingerprint of an episode). |
|  |  |
| FirstAlarmsEncoder class | One-hot encoding of the first k distinct states (first-out alarms) of each episode. |
|  |  |
| EpisodeFeatures class | Descriptive features of episodes: size, timing and alarm co-activation. |
|  |  |
| MaxMinWindowFeatures class | Rolling maxima and minima of process variables (thesis, ch. |
|  |  |
| RollingFeatures class | Trailing-window statistics of process variables (mean, std, min, max, slope, last). |
|  |  |
| extrema_dataset function | Training set of the "max–min" alarm design (thesis, ch. |
|  |  |
|  |

### A.6 Alarm design: alarmkit.design



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| far_mar function | Empirical false and missed alarm rate of a plain limit. |
|  |  |
| roc_table function | FAR and MAR over a range of limits (the ROC curve of an alarm). |
|  |  |
| optimal_limit function | Limit minimising weight * FAR + (1 - weight) * MAR. |
|  |  |
| markov_performance function | FAR, MAR and EDD of an alarm with deadband and delay-timers (Markov chain). |
|  |  |
| evaluate_alarm function | FAR, MAR and EDD of one alarm configuration from recorded data. |
|  |  |
| design_alarm function | Grid search of limit, deadband and delay-timers. |
|  |  |
| detection_delays function | Delay from each fault onset to the first alarm (of alarms) within horizon. |
|  |  |
| filter_signal function | Causal filter of a process signal before the alarm limit is applied. |
|  |  |
| AlarmLimitTree class | Informative alarm limits from a decision tree (thesis, ch. |
|  |  |
| PCAAlarm class | PCA-based multivariate alarm on Hotelling’s T^2 and the Q (SPE) statistic. |
|  |  |
| ModeBasedLimits class | State-based (mode-dependent) alarm limits. |
|  |  |
|  |

### A.7 Correlated alarms: alarmkit.correlation



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| binary_similarity function | Pairwise similarity of the columns of a binary matrix. |
|  |  |
| alarm_similarity function | Similarity of alarms from their binary sequences on a time grid. |
|  |  |
| lagged_correlation function | Cross-correlation of the activation sequences of a and b over lags. |
|  |  |
| correlation_delays function | Best lag and correlation for every pair of alarms (long table). |
|  |  |
| ascm_order function | Order of the alarms that brings similar alarms next to each other (for the ASCM plot). |
|  |  |
| AlarmClusterer class | Groups of correlated alarms (hierarchical clustering of the similarity matrix). |
|  |  |
| redundant_pairs function | Pairs of alarms whose similarity exceeds threshold (candidates for removal or grouping). |
|  |  |
| first_out_alarms function | How often each alarm is the first of an episode (first-out alarm), overall and per label. |
|  |  |
| SIMILARITY_MEASURES constant |  |
|  |  |
| AlarmEmbedding class | Unsupervised embedding of alarms from their contexts ("alarm2vec"). |
|  |  |
|  |

### A.8 Causality and propagation: alarmkit.causality



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| follow_counts function | Counts of ordered pairs a⇒b: b is activated after a within window. |
|  |  |
| dependency function | Dependency measure of heuristic process mining (thesis eq. |
|  |  |
| directionality function | Difference of the transition confidences in the two directions (thesis eq. |
|  |  |
| PropagationNetwork class | Directed network of how alarms (or plant units) follow each other. |
|  |  |
| transfer_entropy function | Transfer entropy from binary sequence x to y in bits. |
|  |  |
| transfer_entropy_matrix function | Transfer entropy between all pairs of alarms (long table). |
|  |  |
| granger_causality function | Does the past of x improve the linear prediction of y? (Granger causality.) |
|  |  |
| granger_matrix function | Pairwise Granger causality of process variables. |
|  |  |
|  |

### A.9 Temporal patterns and suppression: alarmkit.patterns



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| RELATIONS constant |  |
|  |  |
| relation function | Temporal predicate of two events with st1 <= st2 (times in seconds), or None. |
|  |  |
| MultiTemporalMiner class | Frequent multi-temporal patterns of alarm (and action/fault) events. |
|  |  |
| HierarchicalTemporalMiner class | Multi-temporal mining over the levels of the plant hierarchy (thesis, ch. |
|  |  |
| SuppressionRules class | Alarm suppression rules from multi-temporal patterns (thesis, ch. |
|  |  |
| add_fault_events function | Insert the known faults as events (kind="event") so that patterns can start with them. |
|  |  |
| compress function | Grammar-based (Re-Pair) compression of alarm sequences. |
|  |  |
| run_length_compress function | Remove immediate repetitions: a a b b b a→a b a. |
|  |  |
| characteristic_patterns function | Characteristic sub-sequences found by compress, with their frequency. |
|  |  |
| pattern_string function | ("a", "b", "c"), ("B", "O")→"a -B-> b -O-> c". |
|  |  |
| partition_log function | Partition a log into sub-logs by its frequent patterns (Bántay & Abonyi, 2023). |
|  |  |
| transition_times function | Delays between the activations of source and the next activation of target. |
|  |  |
|  |

### A.10 Alarm floods: alarmkit.floods



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| detect_floods function | Alarm floods of an alarm log (ISA-18.2 definition). |
|  |  |
| flood_episodes function | The annunciations of each flood as an EpisodeSet. |
|  |  |
| smith_waterman function | Local alignment score of two alarm sequences. |
|  |  |
| align function | Local alignment with traceback. |
|  |  |
| similarity_matrix function | Pairwise similarity of floods (or any episodes) in [0,1]. |
|  |  |
| FloodClusterer class | Hierarchical clustering of floods on alignment similarity. |
|  |  |
| FloodClassifier class | Nearest-neighbour flood classifier with an "unknown" option (open-set). |
|  |  |
| EarlyFloodClassifier class | Classify a flood while it is still developing. |
|  |  |
| flood_itemsets function | Frequent sets of alarms that annunciate together in floods (Apriori). |
|  |  |
| consensus_pattern function | Alarms that a group of floods share, in their typical order. |
|  |  |
|  |

### A.11 Prediction: alarmkit.prediction



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| next_event_dataset function | All (prefix, next state) pairs of a collection of sequences. |
|  |  |
| NextAlarmPredictor class | Variable-order Markov model of alarm sequences. |
|  |  |
| ProgressionPredictor class | Predict how an alarm sequence continues by alignment to past episodes. |
|  |  |
| AlarmForecaster class | Probability that an alarm will be raised within a horizon, from process data. |
|  |  |
| LSTMSequenceClassifier class | Embedding + LSTM + softmax classifier of alarm sequences, in numpy. |
|  |  |
| top_k_accuracy function | Share of cases whose true class is among the k most probable predictions. |
|  |  |
| predict_sequence function | Roll a next-event model forward: the most probable continuation of prefix. |
|  |  |
| event_tree function | Tree of the probable continuations of a sequence (Abonyi et al., Complexity 2021). |
|  |  |
| sequence_similarity function | Similarity of a predicted and an actual sequence: 1−normalised edit distance. |
|  |  |
| sequence_metrics function | Scores of predicted against actual continuations (Abonyi et al., 2021). |
|  |  |
|  |

### A.12 Fault diagnosis: alarmkit.diagnosis



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| AlarmFaultClassifier class | Fault isolation from alarm episodes with any scikit-learn classifier. |
|  |  |
| fault_signatures function | Alarms that appear in at least min_share of the episodes of each fault. |
|  |  |
| fault_similarity function | Jaccard similarity of the alarm sets of the faults (thesis eq. |
|  |  |
| first_alarm_types function | Number of different first alarms after each fault (thesis Table 4.7) and the most common one. |
|  |  |
| fault_complexity function | Characterise faults by the frequent sequences that follow them (thesis Table 4.4, Fig. |
|  |  |
| EmbeddingAnalysis class | Analysis of a trained alarmkit.prediction.LSTMSequenceClassifier (thesis ch. |
|  |  |
| alarm_importance function | Drop in accuracy when an alarm is removed from all episodes (model-agnostic importance). |
|  |  |
|  |

### A.13 Operator support: alarmkit.operator



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| actionability function | Share of alarms followed by an operator action within window (thesis ch. |
|  |  |
| response_times function | Acknowledgement delay and time to return to normal of each annunciation (s). |
|  |  |
| operator_load function | Annunciated alarms per operator position and time bin. |
|  |  |
| process_map function | Directly-follows map of alarms and operator actions (heuristic process mining). |
|  |  |
| ActionRecommender class | Recommend operator actions from the alarms of the recent past. |
|  |  |
| handover_summary function | Facts of a shift for the handover: load, top alarms, floods, standing alarms, actions. |
|  |  |
| process_model_metrics function | Structural measures of a process map: is it a readable model or a "spaghetti"? |
|  |  |
|  |

### A.14 Operator displays: alarmkit.hmi



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| transition_graph function | Directed graph of the directly-follows transitions of a set of sequences (edge attribute count). |
|  |  |
| workflow_displays function | Number of displays the operator must open to follow each workflow. |
|  |  |
| display_coefficient function | Community coefficient of a display assignment: \sum_i V_{ext}(D_i)/V_{int}(D_i). |
|  |  |
| DisplayDesigner class | Propose operator displays from the event scenarios of a log. |
|  |  |
|  |

### A.15 Rationalisation: alarmkit.rationalization



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| rationalization_worksheet function | One row per alarm with the evidence and suggested review actions. |
|  |  |
| delay_what_if function | Annunciations that on/off delay-timers would have removed from the recorded log. |
|  |  |
| compare_logs function | KPIs of two periods side by side (e.g. |
|  |  |
|  |

### A.16 Operation and MLOps: alarmkit.mlops



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| EpisodeSplit class | Forward-chaining split of time-ordered episodes. |
|  |  |
| ModelCard class | Documentation of a deployed alarm-management model. |
|  |  |
| save_model function | Save a model (pickle) with its model card (JSON and Markdown) into a directory. |
|  |  |
| load_model function | Load a model saved by save_model; returns (model, card). |
|  |  |
| KPIDriftMonitor class | Detect a lasting change in alarm KPIs with the Page–Hinkley test. |
|  |  |
| OnlineAssistant class | Event-by-event operator support. |
|  |  |
| benchmark function | The standard task suite of alarmkit on one dataset. |
|  |  |
| time_split function | Split a log at the time that leaves fraction of the span in the first part. |
|  |  |
|  |

### A.17 Language support: alarmkit.llm



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| situation_context function | Collect the evidence about the situation at now (default: end of the log). |
|  |  |
| build_prompt function | Instructions + evidence for a language model (the model sees nothing else). |
|  |  |
| OperatorAssistant class | Turn alarm evidence into text, with or without a language model. |
|  |  |
| anthropic_llm function | A llm(prompt) function that calls Claude through the anthropic SDK. |
|  |  |
|  |

### A.18 Figures: alarmkit.viz



|  |
|---|
| Object | Purpose |
|  |
|  |  |
| PALETTE constant |  |
|  |  |
| BRAND constant |  |
|  |  |
| plot_timeline function | Gantt chart of annunciations: one row per state, actions as diamonds. |
|  |  |
| plot_alarm_rate function | Annunciated alarms per time bin, with the flood threshold and the ISA target. |
|  |  |
| plot_hdap function | High-density alarm plot: activations of the top alarms per time bin (Kondaveeti et al. |
|  |  |
| plot_pareto function | Top bad actors (bars) and their cumulative share of the load (line). |
|  |  |
| plot_eemua function | EEMUA 191 performance chart: average vs. |
|  |  |
| plot_priority function | Priority distribution of annunciated alarms, one bar per log (target 80/15/5 %). |
|  |  |
| plot_run_lengths function | Run-length distribution of one alarm and its chatter index. |
|  |  |
| plot_chatter function | Chatter indices of the worst alarms (before and after cleaning). |
|  |  |
| plot_durations function | Distribution of annunciation durations (log scale), one curve per log. |
|  |  |
| plot_similarity_map function | Alarm similarity colour map (ASCM): the similarity matrix with similar alarms side by side. |
|  |  |
| plot_dendrogram function |  |
|  |  |
| plot_sunburst function | Sunburst (nested pie) of the alarm load over the levels of the plant hierarchy. |
|  |  |
| plot_network function | Directed network (propagation network, process map) with weighted edges. |
|  |  |
| plot_parallel_sequences function | Parallel coordinates of frequent sequences (thesis Fig. |
|  |  |
| plot_heatmap function |  |
|  |  |
| plot_far_mar function | FAR and MAR against the limit (left) and the ROC curve (right). |
|  |  |
| plot_limits function | A process variable with its alarm limits; abnormal periods shaded. |
|  |  |
| plot_alignment function | Two alarm sequences with the matched positions of their alignment connected. |
|  |  |
| plot_confusion function |  |
|  |  |
| plot_embedding function | Alarms on the first two principal components of the LSTM embedding; the most significant labelled. |
|  |  |
| plot_suppression function | Share of the annunciations of each alarm that the rules predicted (thesis Fig. |
|  |  |
| plot_fault_complexity function | Faults by the number and the maximal length of their characteristic sequences (thesis Fig. |
|  |  |
| plot_drift function |  |
|  |  |
| plot_risk function | Predicted risk of an alarm over time with the actual activations. |
|  |  |
| plot_accuracy_curve function | Accuracy of early classification against the observed time (or number of alarms). |
|  |  |
| plot_kpi_dashboard function | Four-panel overview: alarm rate, bad actors, EEMUA chart and durations. |
|  |  |
| plot_process function | Map of which alarms (left) are answered by which operator actions (right). |
|  |  |
| plot_alarm_tree function | The alarm-design tree of alarmkit.design.AlarmLimitTree: alarm limits at the splits, faults at the leaves. |
|  |  |
| plot_event_tree function | Event tree of alarmkit.prediction.event_tree: probable continuations of a sequence. |
|  |  |
| plot_display_matrix function | Transition counts between events, ordered and framed by display. |
|  |  |
|  |
