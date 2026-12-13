"""
What does each fault do to the alarm system?
============================================

If the times of the faults are known, from a simulator as here or from the
incident records of a plant, they can be put into the log as events. The
frequent sequences that start with a fault event then describe its
consequences, and two questions can be answered with numbers:

* **How complex is a fault?** The number of sequences it starts and their
  length say how much the operator has to take in.
* **Which faults look alike?** Faults whose traces contain the same alarms
  are hard to tell apart from the alarm list.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 7,
   *Mining temporal patterns and suppressing predictable alarms*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 7.5, `Characterising faults by their alarm patterns <https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#sec-7-5>`__
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_fault_complexity, plot_heatmap

res = ak.datasets.load_plant(days=28, state_based=True)
log = ak.patterns.add_fault_events(ak.ChatterFilter().fit_transform(res.log).alarms_only(), res.faults)
faults = [f"F{i}" for i in range(1, 12)]

# %%
# Complexity of the faults
# ------------------------
#
# ``fault_complexity`` counts, for every fault, the sequences that start with
# it, their maximal length and the highest confidence among them.

# [snippet:complexity]
m = ak.MultiTemporalMiner(window="10min", min_support=0.0, min_count=3, min_confidence=0.3, max_length=3,
                          start_states=faults, max_duration=3600).fit(log)
cx = ak.diagnosis.fault_complexity(m.patterns_, faults)
print(cx.round(3).to_string(index=False))
# [/snippet:complexity]

# %%
# The eleven faults behave very differently.
#
# * **F1** (stuck feed valve) starts more than 500 sequences and its first
#   alarm is certain (confidence 1.0). It is impossible to miss and easy to
#   recognise, but it buries the operator in alarms.
# * **F6** and **F9** (reboiler and cooler fouling) start fewer than ten
#   sequences, and the best of them has a confidence of about 0.5. These slow
#   faults show up through different alarms on different occasions. No fixed
#   alarm pattern identifies them; they need trend-based detection
#   (:ref:`limit design <sphx_glr_auto_examples_04_design_plot_02_limit_tree.py>`).
# * **F11** (coolant supply temperature) starts only four sequences, but with
#   confidence 1.0: few alarms, always the same. This is what a well-designed
#   alarm response looks like.
#
# Which faults can be confused, and how do they begin?
# ----------------------------------------------------
#
# The log is cut into traces (alarms less than 60 s apart), each trace gets
# the fault that was active, and ``fault_similarity`` compares the alarm sets
# of the faults. ``first_alarm_types`` lists how many different alarms open
# the traces of each fault.

# [snippet:similarity]
traces = res.log.alarms_only().segment("60s", min_events=2)
df = res.log.to_frame()
labels = []
for e in traces:
    lab = df[(df["start"] >= e.times[0]) & (df["start"] <= e.times[-1]) & (df["fault_id"] != 0)]["fault_id"]
    labels.append(int(lab.mode().iloc[0]) if len(lab) else 0)
fault_traces = traces.with_labels(labels).filter(mask=[lab != 0 for lab in labels])
sim = ak.diagnosis.fault_similarity(fault_traces, min_share=0.3)
print(ak.diagnosis.first_alarm_types(fault_traces).to_string(index=False))
# [/snippet:similarity]
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
plot_fault_complexity(cx, ax=axes[0])
plot_heatmap(sim, ax=axes[1], vmin=0, vmax=1, annotate=True, fmt="{:.2f}", label="Jaccard similarity of alarm sets")
fig.tight_layout()
plt.show()

# %%
# In the heat map most cells are light: the faults raise different alarms. The
# dark off-diagonal cells are the pairs an operator may confuse, such as the
# reboiler fouling and the stuck decanter valve (0.60), which both end in the
# same column alarms. For these the *order* of the first alarms has to decide;
# see :ref:`early fault isolation
# <sphx_glr_auto_examples_09_operator_plot_02_early_isolation.py>`.
#
# The table of first alarms adds a caution about first-out logic: only one
# fault always begins with the same alarm. "The first alarm names the cause"
# holds for few faults.
#
# Take-away
# ---------
#
# * Faults with many certain sequences need **suppression** of the
#   consequences; faults with few uncertain ones need **better detection**.
# * A fault pair with similar alarm sets needs a distinguishing alarm or a
#   sequence-based classifier.
