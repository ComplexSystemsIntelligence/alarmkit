"""
What follows what, and how? Multi-temporal sequences
====================================================

An alarm is an interval: it starts, lasts and ends. Two alarms can therefore
be related in more ways than "before" and "after". Multi-temporal sequence
mining keeps four relations between an earlier-starting alarm and a later one:

* **E** (equal): both start and end together,
* **B** (before): the first has ended when the second starts, at most one
  *window* earlier,
* **D** (during): the second starts and ends while the first is active,
* **O** (overlaps): the second starts while the first is active and outlives
  it.

A pattern such as ``s2-D->s5`` reads "an activation of s5 lies within an
activation of s2". Three numbers describe a pattern:

* **count**: the number of activations of the first alarm that start the
  pattern,
* **support**: the count divided by the number of activations of the most
  frequent alarm,
* **transition confidence**: of the cases in which everything but the last
  step occurred, the share in which the last step followed.

The example first works these out on a database small enough to check by hand,
then shows how the two main parameters decide what the miner finds on the
benchmark plant.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 7,
   *Mining temporal patterns and suppressing predictable alarms*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 7.2, `Relations between alarm intervals <https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#sec-7-2>`__
   * Section 7.3, `Multi-temporal sequences and their measures <https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#sec-7-3>`__
   * Section 7.4, `Mining frequent sequences <https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#sec-7-4>`__
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.viz import PALETTE, plot_timeline

# %%
# Eight events, checked by hand
# -----------------------------
#
# The database has five alarms; ``s2`` is the most frequent with three
# activations, so supports are multiples of 1/3. The window of the *before*
# relation is four minutes.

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
# Read three rows of the table against the timeline:
#
# * ``s2-B->s2``: the first s2 ends at minute 6 and the next starts at 10 (gap
#   4, within the window); the second ends at 15 and the third starts at 16.
#   The third has no successor. Two of three activations start the pattern:
#   count 2, support 0.67, transition confidence 0.67.
# * ``s1-O->s4``: only the second s1 (5–8) overlaps s4 (5–15). Count 1, and
#   since s1 has two activations the transition confidence is 0.5.
# * ``s2-D->s5``: s5 (11–14) lies within the second s2 (10–15). Only one of
#   three s2 activations contains an s5 (transition confidence 0.33), but
#   *every* s5 lies within an s2, so the confidence of the containment is 1.
#
# The last row shows why two confidences are reported. "After s2, expect s5"
# is a poor prediction; "s5 only occurs under s2" is a certain one, and it is
# the statement a suppression rule needs.
#
# The window and the confidence threshold
# ---------------------------------------
#
# On the benchmark plant the faults are inserted into the log as events, and
# only the sequences that *start with a fault* are mined. The window is varied
# from one to thirty minutes; then, for a twenty-minute window, the confidence
# threshold is varied.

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

# %%
# The number of sequences grows eightfold between a window of one minute and
# thirty minutes, and it has not levelled off. This is the usual behaviour: a
# longer window links every fault to more of what happens later, whether or
# not the fault caused it. The right panel shows the remedy. Most sequences
# have a low confidence, and a threshold of 0.5 leaves only a small fraction
# of them.
#
# Take-away
# ---------
#
# * Choose the **window** from the process: as long as the slowest propagation
#   that should still count as one event, and no longer. The delay
#   distribution in :ref:`the suppression example
#   <sphx_glr_auto_examples_06_patterns_plot_03_suppression_rules.py>` measures
#   it.
# * Use the **confidence** threshold, not the support, to separate regularities
#   from coincidences.
# * Clip long-standing alarms (``max_duration``); an alarm that stands for a
#   day "contains" everything.
