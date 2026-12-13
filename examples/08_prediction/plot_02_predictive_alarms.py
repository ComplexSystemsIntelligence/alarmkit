"""
Can an alarm be announced before it is raised?
==============================================

An alarm is raised when a variable crosses its limit. Often the process has
been drifting towards the limit for minutes. A classifier that watches the
recent course of the process variables can estimate the **risk that an alarm
will be raised within the next ten minutes**.

The recipe is ordinary supervised learning:

* **target**: 1 at time *t* if one of the chosen alarms starts within the
  next ten minutes, 0 otherwise (times at which the alarm is already active
  are left out),
* **features**: for every process variable its last value, mean, spread and
  slope over the last five minutes,
* **model**: gradient boosting.

The chosen alarms are the high temperature and pressure alarms of the reactor.
Two weeks are used for training, the following two for testing.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 9,
   *Predicting alarms*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 9.4, `Predictive alarms from process data <https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#sec-9-4>`__
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_risk

res = ak.datasets.load_plant(days=28, state_based=True)
X, log = res.X, res.log
cut = "2025-03-17"

# %%
# Training and evaluation
# -----------------------
#
# ``evaluate`` reports sample-wise measures (is the prediction right at each
# instant?) and event-wise measures (was an alarm announced, and how long
# before?).

# [snippet:forecast]
targets = ["R.T.HI", "R.T.HH", "R.P.HI"]
fc = ak.AlarmForecaster(alarms=targets, horizon="10min", window=60, step=6)
fc.fit(X[X.index < cut], log.filter(end=cut))
print(fc.evaluate(X[X.index >= cut], log.filter(start=cut), threshold=0.5))
# [/snippet:forecast]

day = X.loc["2025-03-20":"2025-03-23"]
alarm_times = log.filter(alarms=targets, start=day.index[0], end=day.index[-1]).to_frame()["start"]
plot_risk(fc.risk(day), alarm_times)
plt.tight_layout()
plt.show()

# %%
# The printed numbers have to be read in two groups.
#
# **Sample-wise.** The AUC of 0.71 says the risk is informative but far from
# perfect. At a threshold of 0.5 the precision is 0.66 (two out of three
# flagged instants are followed by an alarm within ten minutes) and the recall
# is only 0.13: of all instants that *are* within ten minutes of an alarm, the
# model flags one in eight.
#
# **Event-wise.** 67 % of the alarms are preceded by at least one warning, and
# the median warning comes 220 seconds before the alarm.
#
# The two views fit together. The model does not see an alarm coming ten
# minutes ahead. It sees it three to four minutes ahead, when the temperature
# has started to move, and so most of the ten-minute window before an alarm is
# not flagged (low sample-wise recall), although most alarms do get a warning
# (fair event-wise recall).
#
# In the figure, the risk is close to zero most of the time and rises in
# spikes; most spikes sit just before a vertical line (an alarm). Spikes
# without a line are false warnings, lines without a spike are alarms that
# came without notice: sudden faults that no trend announces.
#
# Take-away
# ---------
#
# * Judge a predictive alarm by **alarms warned** and **lead time**, not by
#   sample-wise recall.
# * The lead time is bounded by the process: only drifts can be predicted.
# * A predictive alarm is an alarm. It needs a defined response and counts
#   in the alarm load. If the risk rises reliably minutes before the limit is
#   reached, consider moving the limit instead
#   (:ref:`limit design <sphx_glr_auto_examples_04_design_plot_02_limit_tree.py>`).
