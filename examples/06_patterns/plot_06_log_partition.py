"""
One readable process model per scenario
=======================================

Process mining draws a map of a log: events are nodes, "directly follows"
relations are arrows. For a whole alarm and event log the map is a hairball,
because the log mixes every situation the plant has been in.

The remedy is to divide the log by its frequent patterns. All traces that
contain the same pattern belong to one scenario; within their sub-log the
events that are rare are dropped, and the map of what remains is small.

Two measures say whether a map is readable: its **size** (events and
transitions) and the **definitive index**, the share of event pairs of the
model that occur together in at least one trace. A low index means the model
glues together events that never meet.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 7,
   *Mining temporal patterns and suppressing predictable alarms*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 7.9, `Partitioning the log by its patterns <https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#sec-7-9>`__
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.operator import process_map, process_model_metrics
from alarmkit.viz import PALETTE

alk = ak.datasets.load_alkylation()
traces = alk.episodes(by="trace", min_events=2)

# %%
# Sub-logs of the eight most frequent patterns
# --------------------------------------------
#
# ``min_event_share=0.3`` keeps, in each sub-log, the events present in at
# least 30 % of its traces.

# [snippet:partition]
table, parts = ak.patterns.partition_log(traces, min_count=40, top=8, min_event_share=0.3)
print(table.round(3).to_string(index=False))
# [/snippet:partition]

# %%
# The number of *variants* (distinct traces) tells the scenarios apart. The
# alarm pair A309/A330 has 286 traces in only 6 variants: a rigid, automatic
# sequence. The routine O1084 > O1085 has 483 traces in 386 variants: the
# operators perform the same few actions in almost any order and number.
#
# The process models of the sub-logs
# ----------------------------------

# [snippet:models]
rows = {"whole log": process_model_metrics(process_map(traces, min_count=5), traces)}
for name, sub in parts.items():
    rows[name] = process_model_metrics(process_map(ak.EpisodeSet.from_sequences(sub), min_count=5), sub)
metrics = pd.DataFrame(rows).T
print(metrics.round(3).to_string())
# [/snippet:models]

fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), sharey=True)
m = metrics.iloc[::-1]
for ax, col, lab in zip(axes, ("events", "transitions", "definitive_index"),
                        ("events in the model", "transitions in the model", "definitive index")):
    ax.barh(range(len(m)), m[col], color=[PALETTE[1] if i == "whole log" else PALETTE[0] for i in m.index])
    ax.set_xlabel(lab)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_yticks(range(len(m)), m.index, fontsize=7)
fig.tight_layout()
plt.show()

# %%
# The whole log gives a model of 224 events and 630 transitions with a
# definitive index of 0.18: four out of five event pairs shown on the same map
# never occur in the same trace. Every sub-log gives a model of two to ten
# events with an index of 1.0.
#
# Take-away
# ---------
#
# * Do not mine a process model from a whole log. Partition first.
# * Each sub-log model is small enough to be reviewed with the operators, and
#   it is the unit on which displays are designed
#   (:ref:`display design <sphx_glr_auto_examples_09_operator_plot_05_display_design.py>`).
