"""
Partitioning a log by its frequent patterns
===========================================

The process model of a whole alarm and event log mixes every scenario of the
plant. The traces that contain the same frequent pattern describe one
scenario; their sub-log gives a small process model (Bántay and Abonyi, 2023).
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.operator import process_map, process_model_metrics
from alarmkit.viz import PALETTE

alk = ak.datasets.load_alkylation()
traces = alk.episodes(by="trace", min_events=2)

# [snippet:partition]
table, parts = ak.patterns.partition_log(traces, min_count=40, top=8, min_event_share=0.3)
print(table.round(3).to_string(index=False))
# [/snippet:partition]

# %%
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
