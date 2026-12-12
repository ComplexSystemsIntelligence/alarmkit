"""
Chattering alarms and the chatter index
=======================================

A chattering alarm activates and clears many times within a short period.
The chatter index of Kondaveeti et al. weights the run-length distribution of
an alarm by the inverse run lengths; ignoring run lengths longer than
:math:`\\tau` gives the modified index of the thesis. The run-length based
filter removes the activations that make an alarm chatter and keeps the
informative ones.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_chatter, plot_run_lengths

log = ak.datasets.load_plant(days=28).log

# [snippet:index]
ci = ak.kpi.chatter_index(log, tau=1200)
print(ci.head(5).round(4))
print(ak.kpi.chattering_alarms(log, tau=1200).head(3).round(4).to_string(index=False))
# [/snippet:index]

fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
plot_run_lengths(log, "K.I.HI", tau=1200, ax=axes[0])
plot_run_lengths(log, "SP.L.HI", tau=1200, ax=axes[1])
fig.tight_layout()

# %%
# Run-length based cleaning
# -------------------------
# [snippet:filter]
cf = ak.ChatterFilter(tau=1200, cutoff=0.05).fit(log)
clean = cf.transform(log)
print("run-length limits:", {k: round(v, 1) for k, v in cf.thresholds_.items()})
print("K.I.HI activations:", len(log.filter(alarms=["K.I.HI"])), "->", len(clean.filter(alarms=["K.I.HI"])))
ci_after = ak.kpi.chatter_index(clean, tau=1200)
print("chatter index after:", round(ci_after["K.I.HI"], 4))
# [/snippet:filter]
plot_chatter(ci, ci_after, top=12)
plt.tight_layout()
plt.show()
