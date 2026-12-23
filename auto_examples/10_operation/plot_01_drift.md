> An alarm system that was put in order does not stay in order. Equipment ages, limits are adjusted, the plant is modified. The standards therefore ask for continuous monitoring.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_01_drift.html

# Has the alarm system changed? Detecting drift in daily KPIs

An alarm system that was put in order does not stay in order. Equipment ages, limits are adjusted, the plant is modified. The standards therefore ask for continuous monitoring. The practical difficulty: daily alarm counts are noisy. A fixed limit on the daily count either reports every bad day or misses a moderate change that lasts.

The **Page–Hinkley test** solves this by accumulating. For each day it takes the KPI in units of the baseline spread, subtracts a tolerated change (`delta`), and adds the result to a running sum. In normal operation the terms are mostly negative and nothing builds up. After a lasting increase the sum grows every day, and a drift is reported when it has risen by more than `threshold` above its lowest value. One bad day is not enough; a week of slightly worse days is.

The example joins three weeks of normal operation with three weeks in which faults occur three times as often.

In the book

The method, its parameters and the reading of the results are explained in Chapter 11, *Bringing alarm analytics into operation*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 11.4, [Watching the alarm system for change](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#sec-11-4)

```Python
import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.viz import [plot_drift](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_drift.html#alarmkit.viz.plot_drift)

```

## Baseline, monitor, detection

Chattering and fleeting alarms are filtered first, so the KPIs follow the plant and not the nuisance. Days 3 to 16 are the baseline.

```Python
good = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=21, random_state=11, fault_interval=6.0, state_based=True).log
bad = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=21, random_state=12, fault_interval=2.0, state_based=True).log
bad = ak.AlarmLog(bad.to_frame().assign(start=lambda d: d["start"] + [pd.Timedelta](https://pandas.pydata.org/docs/reference/api/pandas.Timedelta.html#pandas.Timedelta)("21D"),
                                        end=lambda d: d["end"] + [pd.Timedelta](https://pandas.pydata.org/docs/reference/api/pandas.Timedelta.html#pandas.Timedelta)("21D")))
log = ak.ChatterFilter().fit_transform(good.concat(bad))
log = ak.DurationFilter().fit_transform(log)
daily = [ak.kpi.daily_kpis](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.daily_kpis.html#alarmkit.kpi.daily_kpis)(log)[["n_annunciated", "peak_per_10min", "n_unique"]]
baseline = daily.iloc[2:16]                     # two weeks after start-up
mon = ak.KPIDriftMonitor(delta=0.5, threshold=4).fit(baseline)
flags = mon.detect(daily)
print(flags[flags["drift"]].head(5))
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(3, 1, figsize=(9, 6), sharex=True)
for ax, c in zip(axes, daily.columns):
    [plot_drift](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_drift.html#alarmkit.viz.plot_drift)(daily[c], flags[f"{c}_drift"], ax=ax, title=c)
    ax.axvline([pd.Timestamp](https://pandas.pydata.org/docs/reference/api/pandas.Timestamp.html#pandas.Timestamp)("2025-03-24 06:00"), color="gray", ls=":")
fig.tight_layout()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![n_annunciated, peak_per_10min, n_unique](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_01_drift_001.png)

```
            n_annunciated_drift  peak_per_10min_drift  n_unique_drift  drift
period
2025-03-28                 True                 False           False   True
2025-03-30                 True                 False           False   True
2025-04-01                False                  True           False   True
2025-04-03                 True                 False           False   True
2025-04-05                False                 False            True   True

```

The dotted line is the day the plant changes (24 March); the dots are the days on which a drift is reported.

- The first report comes on **28 March**, in the number of annunciations: four days after the change. This delay is the price of not reacting to single days, and it is set by `threshold`.

- The reports continue every other day, in turn for the number of annunciations, the peak rate and the number of different alarms. After a report the sum restarts from zero, so a persisting change is reported again and again until the baseline is renewed.

- Before the change there are high days as well, and none of them is reported.

## Take-away

- Monitor daily KPIs with an accumulating test, not with a fixed limit.

- `delta` is the change you do not want to hear about; `threshold` is your patience. With `delta=0.5` and `threshold=4` a shift of 1.5 baseline standard deviations is reported after about four days.

- A report says *when to look*. The KPI report and [the worksheet](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_04_rationalization.html#sphx-glr-auto-examples-09-operator-plot-04-rationalization-py) say what to look at.

**Total running time of the script:** (0 minutes 28.727 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
