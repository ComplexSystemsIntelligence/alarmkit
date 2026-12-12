"""
Detecting and comparing alarm floods
====================================

A flood starts when ten alarms are annunciated within ten minutes and ends
when the rate falls below five. Two floods with the same root cause raise
similar alarms in a similar order; the Smith–Waterman local alignment finds
the common part even when alarms are missing, inserted or swapped.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import PALETTE, plot_alarm_rate, plot_alignment

res = ak.datasets.load_plant(days=28, state_based=True)
log = ak.ChatterFilter().fit_transform(res.log)

# [snippet:detect]
floods = ak.detect_floods(log, threshold=10, window="10min")
print(len(floods), "floods;", floods[["n_alarms", "n_unique", "peak"]].describe().loc[["mean", "max"]].round(1))
eps = ak.flood_episodes(log, floods, label="fault_id", unique=True)
print(eps)
print(eps.to_log().to_frame().groupby("label").size().rename("alarms per label").head(12).to_dict())
# [/snippet:detect]

fig, ax = plt.subplots(figsize=(9, 2.8))
week = log.filter(start="2025-03-17", end="2025-03-20")
plot_alarm_rate(week, "10min", ax=ax)
for _, f in floods[(floods.start >= "2025-03-17") & (floods.start < "2025-03-20")].iterrows():
    ax.axvspan(f["start"], f["end"], color=PALETTE[3], alpha=0.3, lw=0)
fig.tight_layout()

# %%
# Aligning two floods of the same fault
# -------------------------------------
# [snippet:align]
same = [i for i, e in enumerate(eps) if e.label == 3]
a, b = eps[same[0]].states, eps[same[1]].states
score, pairs = ak.floods.align(a, b)
print("fault 3 floods:", a, b, sep="\n")
print("alignment score", score, "normalised similarity", round(score / min(len(a), len(b)), 2))
# [/snippet:align]
plot_alignment(a, b, pairs, names=("flood 1 (fault 3)", "flood 2 (fault 3)"))
plt.tight_layout()
plt.show()
