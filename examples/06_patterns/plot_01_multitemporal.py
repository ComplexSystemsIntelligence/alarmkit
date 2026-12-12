"""
Multi-temporal sequences
========================

Alarms have a start and an end, so two alarms can be equal, one can happen
before, during or overlapping the other. Multi-temporal patterns keep these
relations; their support counts how often a chain occurs, their confidence
how reliably it continues (Dörgő & Abonyi, 2018).
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.viz import PALETTE, plot_timeline

# [snippet:toy]
# the example database of the thesis (Table 4.2), times in minutes
toy = ak.AlarmLog(pd.DataFrame({
    "alarm": ["s1", "s2", "s3", "s1", "s4", "s2", "s5", "s2"],
    "start": [1, 2, 2, 5, 5, 10, 11, 16], "end": [4, 6, 6, 8, 15, 15, 14, 18]}).assign(
    start=lambda d: pd.to_datetime(d["start"], unit="m"), end=lambda d: pd.to_datetime(d["end"], unit="m")))
m = ak.MultiTemporalMiner(window="4min", min_support=0.3, min_confidence=0.3, min_count=1, max_length=2).fit(toy)
p = m.patterns_[m.patterns_["k"] > 0]
print(p[["pattern", "count", "support", "transition_confidence", "confidence"]].round(2).head(12).to_string(index=False))
# [/snippet:toy]
plot_timeline(toy)

# %%
# Sensitivity to the window and the thresholds (thesis Figs. 4.6–4.7)
# -------------------------------------------------------------------
res = ak.datasets.load_plant(days=28, state_based=True)
log = ak.patterns.add_fault_events(ak.ChatterFilter().fit_transform(res.log).alarms_only(), res.faults)
faults = [f"F{i}" for i in range(1, 12)]
# [snippet:sensitivity]
rows = []
for w in (1, 2, 5, 10, 20, 30):
    mw = ak.MultiTemporalMiner(window=f"{w}min", min_support=0.0, min_count=3, min_confidence=0.2, max_length=3,
                               start_states=faults, max_duration=3600).fit(log)
    rows.append({"window_min": w, "n_patterns": int((mw.patterns_["k"] > 0).sum())})
print(pd.DataFrame(rows).to_string(index=False))
# [/snippet:sensitivity]
fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
d = pd.DataFrame(rows)
axes[0].plot(d["window_min"], d["n_patterns"], marker="o", color=PALETTE[0])
axes[0].set_xlabel("window (min)")
axes[0].set_ylabel("frequent sequences after faults")
conf_rows = []
mw = ak.MultiTemporalMiner(window="20min", min_support=0.0, min_count=3, min_confidence=0.0, max_length=3,
                           start_states=faults, max_duration=3600).fit(log)
for c in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8):
    conf_rows.append((c, int(((mw.patterns_["k"] > 0) & (mw.patterns_["confidence"] >= c)).sum())))
cd = pd.DataFrame(conf_rows, columns=["min_confidence", "n"])
axes[1].plot(cd["min_confidence"], cd["n"], marker="o", color=PALETTE[1])
axes[1].set_xlabel("confidence threshold")
axes[1].set_ylabel("frequent sequences")
fig.tight_layout()
plt.show()
