"""
Watching the alarm system decay
===============================

The performance of an alarm system decays: equipment ages, limits are
changed, new nuisance appears. Daily KPIs of a fortnight of good operation
set the baseline; the Page–Hinkley test flags the day when a KPI shifts. The
KPIs are computed after the chattering and fleeting annunciations are
removed, so that they follow the plant rather than the nuisance.
Here the plant degrades halfway: its faults become three times as frequent.
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.viz import plot_drift

# [snippet:drift]
good = ak.datasets.load_plant(days=21, random_state=11, fault_interval=6.0, state_based=True).log
bad = ak.datasets.load_plant(days=21, random_state=12, fault_interval=2.0, state_based=True).log
bad = ak.AlarmLog(bad.to_frame().assign(start=lambda d: d["start"] + pd.Timedelta("21D"),
                                        end=lambda d: d["end"] + pd.Timedelta("21D")))
log = ak.ChatterFilter().fit_transform(good.concat(bad))
log = ak.DurationFilter().fit_transform(log)
daily = ak.kpi.daily_kpis(log)[["n_annunciated", "peak_per_10min", "n_unique"]]
baseline = daily.iloc[2:16]                     # two weeks after start-up
mon = ak.KPIDriftMonitor(delta=0.5, threshold=4).fit(baseline)
flags = mon.detect(daily)
print(flags[flags["drift"]].head(5))
# [/snippet:drift]
fig, axes = plt.subplots(3, 1, figsize=(9, 6), sharex=True)
for ax, c in zip(axes, daily.columns):
    plot_drift(daily[c], flags[f"{c}_drift"], ax=ax, title=c)
    ax.axvline(pd.Timestamp("2025-03-24 06:00"), color="gray", ls=":")
fig.tight_layout()
plt.show()
