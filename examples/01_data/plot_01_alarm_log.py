"""
The alarm log
=============

An alarm and event (A&E) log has one row per annunciation. ``AlarmLog``
reads any table with an activation time and an alarm (or tag + condition),
turns DCS exports with one row per transition into intervals, and gives the
binary matrices, counts and traces that the analyses need.
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.viz import plot_timeline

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

# [snippet:transitions]
dcs = pd.DataFrame({
    "time": t0 + pd.to_timedelta([5, 20, 90, 190, 200], unit="s"),
    "alarm": ["TI-101.HI"] * 5,
    "event": ["ALM", "ACK", "RTN", "ALM", "RTN"],
})
print(ak.AlarmLog.from_transitions(dcs).to_frame()[["alarm", "start", "end", "ack"]])
# [/snippet:transitions]

# %%
# Matrices and traces
# -------------------
# [snippet:matrices]
B = log.to_binary("1min", mode="active")          # time x state, 1 while active
print(B.sum())
traces = log.segment(gap="60s")                   # chains separated by quiet periods
print(traces, traces.sequences)
# [/snippet:matrices]

# %%
# The real log of an alkylation plant
# -----------------------------------
# [snippet:alkylation]
alk = ak.datasets.load_alkylation()
print(alk)
print(alk.summary().head(5)[["kind", "count"]])
# [/snippet:alkylation]

plot_timeline(log, color_by="priority")
plt.tight_layout()
plt.show()
