> Process mining draws a map of a log: events are nodes, “directly follows” relations are arrows. For a whole alarm and event log the map is a hairball, because the log mixes every situation the plant has been in.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_06_log_partition.html

# One readable process model per scenario

Process mining draws a map of a log: events are nodes, “directly follows” relations are arrows. For a whole alarm and event log the map is a hairball, because the log mixes every situation the plant has been in.

The remedy is to divide the log by its frequent patterns. All traces that contain the same pattern belong to one scenario; within their sub-log the events that are rare are dropped, and the map of what remains is small.

Two measures say whether a map is readable: its **size** (events and transitions) and the **definitive index**, the share of event pairs of the model that occur together in at least one trace. A low index means the model glues together events that never meet.

In the book

The method, its parameters and the reading of the results are explained in Chapter 7, *Mining temporal patterns and suppressing predictable alarms*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 7.9, [Partitioning the log by its patterns](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#sec-7-9)

```Python
import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.operator import [process_map](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.process_map.html#alarmkit.operator.process_map), [process_model_metrics](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.process_model_metrics.html#alarmkit.operator.process_model_metrics)
from alarmkit.viz import [PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)

alk = [ak.datasets.load_alkylation](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_alkylation.html#alarmkit.datasets.load_alkylation)()
traces = alk.episodes(by="trace", min_events=2)

```

## Sub-logs of the eight most frequent patterns

`min_event_share=0.3` keeps, in each sub-log, the events present in at least 30 % of its traces.

```Python
table, parts = [ak.patterns.partition_log](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.partition_log.html#alarmkit.patterns.partition_log)(traces, min_count=40, top=8, min_event_share=0.3)
print(table.round(3).to_string(index=False))

```

```
      pattern  length  traces  share  events  distinct_events  variants
O1084 > O1085       2     483  0.177    5938                7       386
O1085 > O1084       2     459  0.168    5521                7       371
  A309 > A330       2     286  0.105     598                2         6
  A330 > A309       2     275  0.101     581                2         7
O1132 > O1136       2     260  0.095    3954               10       231
O1133 > O1084       2     245  0.090    4661                9       221
O1084 > O1081       2     225  0.083    3405                8       190
O1084 > O1133       2     213  0.078    3981                9       193

```

The number of *variants* (distinct traces) tells the scenarios apart. The alarm pair A309/A330 has 286 traces in only 6 variants: a rigid, automatic sequence. The routine O1084 > O1085 has 483 traces in 386 variants: the operators perform the same few actions in almost any order and number.

## The process models of the sub-logs

```Python
rows = {"whole log": [process_model_metrics](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.process_model_metrics.html#alarmkit.operator.process_model_metrics)([process_map](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.process_map.html#alarmkit.operator.process_map)(traces, min_count=5), traces)}
for name, sub in parts.items():
    rows[name] = [process_model_metrics](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.process_model_metrics.html#alarmkit.operator.process_model_metrics)([process_map](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.process_map.html#alarmkit.operator.process_map)(ak.EpisodeSet.from_sequences(sub), min_count=5), sub)
metrics = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(rows).T
print(metrics.round(3).to_string())
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 3, figsize=(11, 3.4), sharey=True)
m = metrics.iloc[::-1]
for ax, col, lab in zip(axes, ("events", "transitions", "definitive_index"),
                        ("events in the model", "transitions in the model", "definitive index")):
    ax.barh(range(len(m)), m[col], color=[[PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)[1] if i == "whole log" else [PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)[0] for i in m.index])
    ax.set_xlabel(lab)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_yticks(range(len(m)), m.index, fontsize=7)
fig.tight_layout()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 06 log partition](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_06_log_partition_001.png)

```
               events  transitions  density  flow_hierarchy  global_efficiency  definitive_index
whole log       224.0        630.0    0.013           0.165              0.164             0.181
O1084 > O1085     7.0         42.0    1.000           0.000              1.000             1.000
O1085 > O1084     7.0         42.0    1.000           0.000              1.000             1.000
A309 > A330       2.0          2.0    1.000           0.000              1.000             1.000
A330 > A309       2.0          2.0    1.000           0.000              1.000             1.000
O1132 > O1136    10.0         85.0    0.944           0.000              1.000             1.000
O1133 > O1084     9.0         64.0    0.889           0.000              0.972             1.000
O1084 > O1081     8.0         50.0    0.893           0.000              0.982             1.000
O1084 > O1133     9.0         61.0    0.847           0.000              0.986             1.000

```

The whole log gives a model of 224 events and 630 transitions with a definitive index of 0.18: four out of five event pairs shown on the same map never occur in the same trace. Every sub-log gives a model of two to ten events with an index of 1.0.

## Take-away

- Do not mine a process model from a whole log. Partition first.

- Each sub-log model is small enough to be reviewed with the operators, and it is the unit on which displays are designed ([display design](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_05_display_design.html#sphx-glr-auto-examples-09-operator-plot-05-display-design-py)).

**Total running time of the script:** (0 minutes 5.011 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
