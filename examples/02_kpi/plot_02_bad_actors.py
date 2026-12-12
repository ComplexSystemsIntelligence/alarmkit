"""
Bad actors, high-density alarm plot and priorities
==================================================

A few alarms usually cause most of the load. The Pareto chart ranks them,
the high-density alarm plot (HDAP) shows when they are active, and the
priority distribution shows whether the operator can tell urgent alarms from
the rest.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_hdap, plot_pareto, plot_priority

res = ak.datasets.load_plant(days=28)
log = res.log

# [snippet:pareto]
top = ak.kpi.top_bad_actors(log, 10)
print(top.round(3).to_string(index=False))
plot_pareto(log, 10)
# [/snippet:pareto]

# %%
# High-density alarm plot
# -----------------------
plot_hdap(log, freq="4h", top=20)

# %%
# Priority distribution
# ---------------------
# [snippet:priority]
print(ak.kpi.priority_distribution(log).round(3))
plot_priority({"benchmark plant": log})
# [/snippet:priority]
plt.tight_layout()
plt.show()
