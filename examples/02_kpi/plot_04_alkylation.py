"""
The industrial alkylation log
=============================

The anonymised alarm and operator-action log of the HF alkylation plant
(September–December 2020) has activation times only. Load metrics, bad
actors and the actionability of the alarms (share followed by an operator
action within a minute, thesis ch. 2) are computed as on any log.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_alarm_rate, plot_pareto

alk = ak.datasets.load_alkylation()

# [snippet:alk]
m = ak.kpi.load_metrics(alk)
print(m.round(2))
act = ak.actionability(alk, window="60s")
print("actioned within 60 s:", round(act["overall"], 3))
print(act["per_alarm"].head(8).round(2).to_string(index=False))
# [/snippet:alk]

fig, axes = plt.subplots(2, 1, figsize=(9, 6))
plot_alarm_rate(alk, "1h", threshold=None, target=6, ax=axes[0])
axes[0].set_ylabel("alarms / hour")
plot_pareto(alk, 10, ax=axes[1])
fig.tight_layout()
plt.show()
