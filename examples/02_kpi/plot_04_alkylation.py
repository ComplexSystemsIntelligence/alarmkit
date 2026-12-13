"""
A real plant: load and actionability of the alkylation unit
===========================================================

The alkylation log is real: four months of alarms and operator actions from a
refinery unit. It has activation times only, so durations, chatter and stale
alarms cannot be computed, but it has something the simulated plant cannot
offer in the same way: the logged actions of real operators. The example
measures the load and then asks of every alarm how often an operator action
follows it.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 3,
   *Measuring alarm-system performance*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 3.4, `The operator's perspective <https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#sec-3-4>`__
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_alarm_rate, plot_pareto

alk = ak.datasets.load_alkylation()

# %%
# Load and actionability
# ----------------------
#
# The *actionability* of an alarm is the share of its annunciations that are
# followed by an operator action within a time window, here 60 seconds. It is
# the most direct data-based test of the definition of an alarm: something
# that requires a response.

# [snippet:alk]
m = ak.kpi.load_metrics(alk)
print(m.round(2))
act = ak.actionability(alk, window="60s")
print("actioned within 60 s:", round(act["overall"], 3))
print(act["per_alarm"].head(8).round(2).to_string(index=False))
# [/snippet:alk]

# %%
# **Load.** On average this unit is within the targets: 2.1 alarms per hour
# (target 6) and 51 per day (target 150). The peak is not: 32 alarms in ten
# minutes, and 22 floods in four months. This is the profile of a reasonably
# maintained system that still fails in upsets, a very different patient from
# the benchmark plant.
#
# **Actionability.** Overall, 16 % of the alarms are followed by a logged
# action within a minute. The differences between alarms are large and
# informative:
#
# * ``A309`` and ``A330``, the two most frequent alarms, are answered in only
#   2 to 3 % of the cases. Together they are a quarter of the load. An alarm
#   that is almost never answered either needs no response or is being ignored;
#   in both cases it should be reviewed first.
# * ``A235``, ``A240`` and ``A259`` are answered in 36 to 44 % of the cases.
#   These alarms do their job.
#
# One caution: not every action reaches the log. A valve turned in the field
# or a telephone call leaves no trace, so actionability is a lower bound and
# should be compared between alarms of one plant, not between plants.
#
# Alarm rate and bad actors
# -------------------------

fig, axes = plt.subplots(2, 1, figsize=(9, 6))
plot_alarm_rate(alk, "1h", threshold=None, target=6, ax=axes[0])
axes[0].set_ylabel("alarms / hour")
plot_pareto(alk, 10, ax=axes[1])
fig.tight_layout()
plt.show()

# %%
# The hourly rate (top) stays under the target of six most of the time, with
# isolated spikes. The Pareto chart (bottom) is led by the two alarms that
# nobody answers.
#
# .. rubric:: Take-away
#
# Counting which alarms are answered turns the definition of an alarm into a
# measurement. The most frequent alarms of a plant are often the least
# actionable ones, and that combination, frequent and unanswered, is the
# strongest argument a rationalisation team can bring to the table.
