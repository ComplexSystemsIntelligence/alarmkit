> Simulate (and cache) the benchmark plant of PlantSimulator. The default is two weeks of operation sampled every 5 s, with a fault every three hours on average.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html

# alarmkit.datasets.load_plant

alarmkit.datasets.load_plant(*days=14*, *random_state=0*, *fault_interval=3.0*, *nuisance=True*, *state_based=False*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/datasets/loaders.html#load_plant)

Simulate (and cache) the benchmark plant of [`PlantSimulator`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.PlantSimulator.html#alarmkit.datasets.PlantSimulator).

The default is two weeks of operation sampled every 5 s, with a fault every three hours on average. Repeated calls with the same arguments return the same (cached) result.

## Examples using `alarmkit.datasets.load_plant`

!

[The benchmark plant](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/01_data/plot_02_plant_simulator.html)

The benchmark plant

!

[Is the operator overloaded? Load metrics and the EEMUA chart](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_01_load_metrics.html)

Is the operator overloaded? Load metrics and the EEMUA chart

!

[Which alarms cause the load? Bad actors, HDAP and priorities](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_02_bad_actors.html)

Which alarms cause the load? Bad actors, HDAP and priorities

!

[Quality versus quantity: a rationalisation that the alarm rate does not see](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/02_kpi/plot_03_quality_vs_quantity.html)

Quality versus quantity: a rationalisation that the alarm rate does not see

!

[Chattering alarms: the chatter index and run-length based cleaning](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_01_chatter_index.html)

Chattering alarms: the chatter index and run-length based cleaning

!

[Fleeting and standing alarms, and what delay-timers would have done](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_02_delays_and_durations.html)

Fleeting and standing alarms, and what delay-timers would have done

!

[Where to put a limit: false alarms, missed alarms and detection delay](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_01_far_mar.html)

Where to put a limit: false alarms, missed alarms and detection delay

!

[Limits that identify faults: alarm design with a decision tree](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_02_decision_tree_limits.html)

Limits that identify faults: alarm design with a decision tree

!

[Beyond single limits: multivariate alarms and mode-based limits](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_03_multivariate_and_modes.html)

Beyond single limits: multivariate alarms and mode-based limits

!

[Which alarms belong together? Similarity maps, clusters and embeddings](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_01_similarity_map.html)

Which alarms belong together? Similarity maps, clusters and embeddings

!

[Where do disturbances travel? The propagation network of production units](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_02_propagation.html)

Where do disturbances travel? The propagation network of production units

!

[Cause or coincidence? Transfer entropy and Granger causality](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_03_transfer_entropy.html)

Cause or coincidence? Transfer entropy and Granger causality

!

[What follows what, and how? Multi-temporal sequences](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_01_multitemporal.html)

What follows what, and how? Multi-temporal sequences

!

[What does each fault do to the alarm system?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_02_fault_characterization.html)

What does each fault do to the alarm system?

!

[Which alarms can be predicted, and safely suppressed?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_03_suppression_rules.html)

Which alarms can be predicted, and safely suppressed?

!

[From areas to alarms: mining along the plant hierarchy](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_04_hierarchical.html)

From areas to alarms: mining along the plant hierarchy

!

[When was the operator flooded, and are two floods the same?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_01_flood_detection.html)

When was the operator flooded, and are two floods the same?

!

[Which floods keep coming back? Clustering floods into types](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_02_flood_clustering.html)

Which floods keep coming back? Clustering floods into types

!

[What is this flood? Early and open-set classification](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_03_flood_classification.html)

What is this flood? Early and open-set classification

!

[Can an alarm be announced before it is raised?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_02_predictive_alarms.html)

Can an alarm be announced before it is raised?

!

[A recurrent network that reads alarm sequences](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_03_lstm.html)

A recurrent network that reads alarm sequences

!

[What did the recurrent network learn about the alarms?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_01_embedding.html)

What did the recurrent network learn about the alarms?

!

[How early can a fault be named?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_02_early_isolation.html)

How early can a fault be named?

!

[Where should the rationalisation team start?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_04_rationalization.html)

Where should the rationalisation team start?

!

[Do the displays fit the scenarios?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_05_display_design.html)

Do the displays fit the scenarios?

!

[Has the alarm system changed? Detecting drift in daily KPIs](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_01_drift.html)

Has the alarm system changed? Detecting drift in daily KPIs

!

[All models together: an online assistant and its explanations](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_02_online_assistant.html)

All models together: an online assistant and its explanations

!

[How good is a method, and how sure are we? A benchmark and model cards](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_03_benchmark.html)

How good is a method, and how sure are we? A benchmark and model cards

!

[From the log to a saved model: pipelines, honest validation, hand-over](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_04_pipeline.html)

From the log to a saved model: pipelines, honest validation, hand-over
