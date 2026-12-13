"""
Has the alarm system changed? Detecting drift in daily KPIs
===========================================================

An alarm system that was put in order does not stay in order. Equipment ages,
limits are adjusted, the plant is modified. The standards therefore ask for
continuous monitoring. The practical difficulty: daily alarm counts are noisy.
A fixed limit on the daily count either reports every bad day or misses a
moderate change that lasts.

The **Page–Hinkley test** solves this by accumulating. For each day it takes
the KPI in units of the baseline spread, subtracts a tolerated change
(``delta``), and adds the result to a running sum. In normal operation the
terms are mostly negative and nothing builds up. After a lasting increase the
sum grows every day, and a drift is reported when it has risen by more than
``threshold`` above its lowest value. One bad day is not enough; a week of
slightly worse days is.

The example joins three weeks of normal operation with three weeks in which
faults occur three times as often.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 11,
   *Bringing alarm analytics into operation*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 11.4, `Watching the alarm system for change <https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#sec-11-4>`__
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.viz import plot_drift

# %%
# Baseline, monitor, detection
# ----------------------------
#
# Chattering and fleeting alarms are filtered first, so the KPIs follow the
# plant and not the nuisance. Days 3 to 16 are the baseline.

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

# %%
# The dotted line is the day the plant changes (24 March); the dots are the
# days on which a drift is reported.
#
# * The first report comes on **28 March**, in the number of annunciations:
#   four days after the change. This delay is the price of not
#   reacting to single days, and it is set by ``threshold``.
# * The reports continue every other day, in turn for the number of
#   annunciations, the peak rate and the number of different alarms. After a
#   report the sum restarts from zero, so a persisting change is reported
#   again and again until the baseline is renewed.
# * Before the change there are high days as well, and none of them is
#   reported.
#
# Take-away
# ---------
#
# * Monitor daily KPIs with an accumulating test, not with a fixed limit.
# * ``delta`` is the change you do not want to hear about; ``threshold`` is
#   your patience. With ``delta=0.5`` and ``threshold=4`` a shift of 1.5
#   baseline standard deviations is reported after about four days.
# * A report says *when to look*. :ref:`The KPI report
#   <sphx_glr_auto_examples_02_kpi_plot_01_kpi_report.py>` and :ref:`the
#   worksheet <sphx_glr_auto_examples_09_operator_plot_04_rationalization.py>`
#   say what to look at.
