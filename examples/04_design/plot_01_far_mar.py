"""
False alarms, missed alarms and detection delay
===============================================

An alarm limit separates two overlapping distributions: the values of a
variable in normal operation and after a fault. Moving the limit trades
false alarms for missed ones; deadbands and delay-timers trade both for
detection delay. The Markov-chain analysis of Adnan, Izadi and Chen gives
the three rates of any configuration from the per-sample probabilities.
"""

import matplotlib.pyplot as plt
import numpy as np

import alarmkit as ak
from alarmkit.viz import PALETTE, plot_far_mar

res = ak.datasets.load_plant(days=28)

# [snippet:data]
x = res.X["R.T"]
normal = x[res.labels == 0].to_numpy()
abnormal = x[res.labels == 3].to_numpy()          # reactor coolant valve stuck closed
table = ak.design.roc_table(normal, abnormal, high=True)
best = ak.design.optimal_limit(normal, abnormal, weight=0.5)
current = res.mad.limits()["R.T"]["HI"]
print("current HI limit", round(current, 2), "-> FAR/MAR", np.round(ak.design.far_mar(normal, abnormal, current), 3))
print("balanced limit  ", round(best, 2), "-> FAR/MAR", np.round(ak.design.far_mar(normal, abnormal, best), 3))
# [/snippet:data]
plot_far_mar(table, chosen=current)
plt.tight_layout()

# %%
# Deadband and delay-timers
# -------------------------
# [snippet:markov]
grid = ak.design.design_alarm(normal, abnormal, limits=[best], deadbands=(0.0, 0.5, 1.0),
                              on_delays=(1, 2, 3, 5), off_delays=(1, 3), weights=(1, 1, 0.01))
print(grid.head(6).round(4).to_string(index=False))
# [/snippet:markov]

fig, ax = plt.subplots(figsize=(6, 3.4))
for i, db in enumerate((0.0, 0.5, 1.0)):
    g = grid[(grid.deadband == db) & (grid.off_delay == 1)].sort_values("on_delay")
    ax.plot(g["far"], g["edd"] * res.info["dt"], marker="o", color=PALETTE[i], label=f"deadband {db} °C")
    for _, r in g.iterrows():
        ax.annotate(f"n={int(r.on_delay)}", (r["far"], r["edd"] * res.info["dt"]), fontsize=7, xytext=(3, 2),
                    textcoords="offset points")
ax.set_xscale("log")
ax.set_xlabel("false alarm rate")
ax.set_ylabel("expected detection delay (s)")
ax.legend(frameon=False, fontsize=8)
plt.tight_layout()
plt.show()

# %%
# Filtering the signal instead of delaying the alarm
# --------------------------------------------------
# [snippet:filter]
for n in (1, 6, 12):                                   # moving average over n samples
    far, mar = ak.design.far_mar(ak.design.filter_signal(normal, "ma", n),
                                 ak.design.filter_signal(abnormal, "ma", n), 160.5)
    print(f"moving average of {n:2d} samples: FAR {far:.4f}  MAR {mar:.4f}")
# [/snippet:filter]
