"""
The alarm log
=============

Every analysis of an alarm system starts from the alarm and event (A&E)
journal of the control system. This example shows the three steps that turn a
journal into something a method can work on:

1. build an :class:`~alarmkit.AlarmLog` from a table of annunciations, or from
   a DCS export with one row per transition;
2. derive the three representations that the later chapters use: the binary
   activity matrix, the alarm counts and the traces;
3. load the real log of an industrial alkylation plant and read its summary.

The data are six events, small enough to check every number by hand.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 2,
   *Alarm data: logs, configuration, hierarchy and benchmarks*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 2.1, `The alarm and event log <https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html#sec-2-1>`__
   * Section 2.4, `The alkylation-plant log <https://complexsystemsintelligence.github.io/alarmkit/book/02-alarm-data-logs-configuration-hierarchy.html#sec-2-4>`__
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.viz import plot_timeline

# %%
# From a table of annunciations
# -----------------------------
# An *annunciation* is one activation of one alarm: a tag with a condition
# (``TI-101.HI``), active from ``start`` to ``end``. Operator actions are
# events without an end. Only ``start`` and the name of the alarm are
# required; priority, kind and any other column are kept if present.

# [snippet:construct]
t0 = pd.Timestamp("2025-05-01 08:00")
events = pd.DataFrame({
    "tag":       ["TI-101", "PI-205", "TI-101", "LI-310", "PI-205", "FV-101"],
    "condition": ["HI",     "LO",     "HI",     "HH",     "LO",     ""],
    "start": t0 + pd.to_timedelta([5, 40, 190, 195, 240, 270], unit="s"),
    "end":   t0 + pd.to_timedelta([90, 120, 200, 540, 360, None], unit="s"),
    "priority": [3, 2, 3, 1, 2, None],
    "kind": ["alarm", "alarm", "alarm", "alarm", "alarm", "action"],
})
log = ak.AlarmLog(events)
print(log)
print(log.durations().tolist())
# [/snippet:construct]

# %%
# The summary line says what the log contains: five alarm annunciations of
# four different alarm states and one operator action. The durations already
# tell a story. The second activation of ``TI-101.HI`` lasted ten seconds: no
# operator can respond in that time, so this annunciation is a *fleeting*
# alarm, the first kind of nuisance alarm treated in the book. The priority-1
# alarm ``LI-310.HH`` was active for almost six minutes and was the one that
# the operator answered with the action on ``FV-101``.
#
# From a journal of transitions
# -----------------------------
# Most control systems export one row per transition: the alarm activates
# (ALM), is acknowledged (ACK) and returns to normal (RTN).
# ``from_transitions`` pairs each activation with its next return to normal
# and attaches the acknowledgement.

# [snippet:transitions]
dcs = pd.DataFrame({
    "time": t0 + pd.to_timedelta([5, 20, 90, 190, 200], unit="s"),
    "alarm": ["TI-101.HI"] * 5,
    "event": ["ALM", "ACK", "RTN", "ALM", "RTN"],
})
print(ak.AlarmLog.from_transitions(dcs).to_frame()[["alarm", "start", "end", "ack"]])
# [/snippet:transitions]

# %%
# Five rows became two annunciations. The first was acknowledged after 15
# seconds; the second returned to normal before anyone acknowledged it
# (``NaT``), which is how a fleeting alarm looks in a journal. The share of
# such annunciations is one of the operator-related indicators of the
# performance chapter.
#
# Three representations
# ---------------------
# * The **binary matrix** has one row per time bin and one column per alarm
#   state; a cell is 1 while the alarm is active. Correlation and causality
#   analysis work on it.
# * **Counts** per time bin are the alarm rate.
# * **Traces** are chains of events separated by quiet periods longer than a
#   gap; every sequence method (pattern mining, alignment, prediction) works on
#   such episodes.

# [snippet:matrices]
B = log.alarms_only().to_binary("1min", mode="active")   # time x state, 1 while active
print(B.sum())
traces = log.segment(gap="60s")                           # chains separated by quiet periods
print(traces, traces.sequences)
# [/snippet:matrices]

# %%
# ``LI-310.HH`` is active in six of the one-minute bins, ``TI-101.HI`` in
# three. With a gap of 60 seconds the log falls into two traces: the first
# disturbance (temperature, then pressure) and, a minute later, the second one,
# which ends with the operator action. The gap is the only parameter of the
# segmentation and should be chosen from the dynamics of the plant: longer
# than the time a disturbance needs to travel from one alarm to the next,
# shorter than the time between unrelated events.
#
# A real log
# ----------
# The anonymised log of an alkylation plant contains activation times only,
# the most common kind of industrial log. Alarm codes start with ``A``,
# operator actions with ``O``.

# [snippet:alkylation]
alk = ak.datasets.load_alkylation()
print(alk)
print(alk.summary().head(5)[["kind", "count"]])
# [/snippet:alkylation]

# %%
# Four months, 28,536 events, and the five most frequent of them are all
# operator actions: the operators of this plant act about three and a half
# times as often as the alarm system speaks (22,284 actions against 6,252
# alarms). A log like this is as much a record of how the plant is operated as
# of how it alarms, which is why the later chapters mine alarms and actions
# together.
#
# The timeline
# ------------
# The timeline is the first plot to draw of any log or of any interesting
# period: one row per alarm state, a bar from activation to return to normal.

plot_timeline(log, color_by="priority")
plt.tight_layout()
plt.show()

# %%
# The two disturbances are visible as two groups of bars, and the diamond
# marks the operator action that follows the priority-1 level alarm.
#
# .. rubric:: Take-away
#
# An alarm log is a set of intervals, not a list of time stamps. Durations,
# overlaps and the order of activations are all information, and each of the
# three representations keeps a different part of it: the binary matrix keeps
# co-activity, the counts keep the load, the traces keep the order.
