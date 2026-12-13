"""
Limits that identify faults: alarm design with a decision tree
==============================================================

An operator does not read alarms one by one; the *combination* of a few alarms
is the fingerprint of a malfunction. If alarms are to identify faults, their
limits should be placed where the faults become distinguishable from normal
operation and from each other. That is a classification problem, and a
decision tree solves it in a form an operator can read (Dörgő, Palazoglu and
Abonyi, 2021).

Every split of the tree, ``variable <= threshold``, is an alarm limit. The
variables the tree never uses need no alarm for fault identification. The tree
itself is the diagnostic rule.

The example

1. trains the tree on the *extrema* of the process variables after each
   fault,
2. reads the alarm limits off the tree,
3. runs the tree online on a fortnight it has never seen.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 5,
   *Designing informative alarms*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 5.2, `Limits that identify faults <https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#sec-5-2>`__
"""

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import accuracy_score
from sklearn.model_selection import cross_val_score

import alarmkit as ak
from alarmkit.preprocessing import extrema_dataset
from alarmkit.viz import plot_alarm_tree, plot_confusion

res = ak.datasets.load_plant(days=28)
names = res.fault_names()

# %%
# Training on extrema
# -------------------
#
# During a fault some variables are already abnormal while others have not
# moved yet, so individual samples are a poor description of a fault.
# ``extrema_dataset`` turns every fault occurrence into *one* sample: the
# maximum and minimum of every variable in the first ten minutes (120 samples)
# after the onset. Windows of the same length from normal operation are the
# class "normal".

# [snippet:train]
S, y = extrema_dataset(res.X, res.labels.to_numpy(), horizon=120, normal_window=120,   # 10 min after onset
                      normal_samples=600)
tree = ak.AlarmLimitTree(max_depth=6, min_samples_leaf=2, random_state=0)
print("10-fold CV accuracy:", cross_val_score(tree, S, y, cv=10).mean().round(3))
tree.fit(S, y)
print(tree.n_alarms_, "alarms are needed:")
print(tree.alarm_limits_[["variable", "condition", "limit", "samples"]].round(2).to_string(index=False))
# [/snippet:train]

# %%
# **Accuracy.** A tree of depth six classifies the faults with 92 % ten-fold
# cross-validated accuracy from what happens in their first ten minutes.
#
# **The alarms.** The tree needs 17 limits on 10 of the 26 variables; sixteen
# variables need no alarm at all to identify these eleven faults. The table is
# worth reading line by line:
#
# * The first limit, reactor temperature above 161.01, is almost exactly the
#   configured high limit (161.03). The tree confirms that limit from the side
#   of the faults.
# * ``R.CWT``, the coolant supply temperature, appears four times with
#   thresholds between 38.9 and 46.1. One variable needs a low, a lower and a
#   high alarm to tell three faults apart. This is how HI/HH and LO/LL pairs
#   should be justified: by what each level distinguishes.
# * The ``samples`` column says how many training samples reach each split.
#   Limits that rest on a handful of samples (6, 17, 18) are the least
#   reliable and the first candidates for pruning.
#
# The tree
# --------
#
# The upper three levels of the tree. Every box is an alarm limit; every path
# from the top to a leaf is a rule of the form "if these alarms are active, it
# is fault F".

plot_alarm_tree(tree, max_depth=3, class_names={0: "normal"} | {f: f"F{f}" for f in tree.classes_ if f != 0})

# %%
# Online fault identification
# ---------------------------
#
# Cross-validation used the full ten minutes after each onset. Online, the
# tree sees the extrema of a sliding ten-minute window and must decide while
# the fault is still developing. The test data are two weeks simulated with a
# different random seed.

# [snippet:online]
test = ak.datasets.load_plant(days=14, random_state=7)          # an unseen fortnight
pred = tree.identify(test.X, window=120)
truth = test.labels.to_numpy()
fault_mask = truth != 0
# normal operation: no fault in the current window nor in the 30 minutes before it
quiet = test.labels.ne(0).rolling(480, min_periods=1).max().to_numpy() == 0
print("sample-wise accuracy during faults:", round(accuracy_score(truth[fault_mask], pred[fault_mask]), 3))
print("false identification in normal operation:", round(float(np.mean(pred[quiet] != 0)), 3))
# per fault occurrence: the first class the tree names after the onset, and when
rows = []
for _, f in test.faults.iterrows():
    i0, i1 = test.X.index.get_indexer([f["start"], f["end"]], method="nearest")
    hit = np.flatnonzero(pred[i0:i1 + 120] != 0)
    rows.append((f["fault_id"], pred[i0 + hit[0]] if len(hit) else 0, hit[0] * test.info["dt"] if len(hit) else np.nan))
first = np.array(rows, dtype=float)
print("occurrences identified correctly:", round(float(np.mean(first[:, 0] == first[:, 1])), 3),
      " median delay:", np.nanmedian(first[:, 2]), "s")
# [/snippet:online]
# %%
# Three numbers, three different statements:
#
# * **False identification in normal operation: 0.4 %.** The limits are quiet
#   when nothing is wrong.
# * **Sample-wise accuracy during faults: 37 %.** Low, and expected: every
#   fault starts before its symptoms reach the limits, and during that time
#   the tree correctly says "normal".
# * **Per occurrence: 63 % identified correctly, median delay 205 s.** For
#   each fault, the *first* class the tree names is the right one in two cases
#   out of three, about three and a half minutes after the onset.
#
# The second number describes the physics of the faults, the third the
# usefulness of the alarms. Always check which of the two a paper reports.
#
# Which faults are confused?
# --------------------------

plot_confusion(first[:, 0].astype(int), first[:, 1].astype(int), labels=list(range(0, 12)))
plt.tight_layout()
plt.show()

# %%
# Rows are the true faults, columns the first class named by the tree. The
# confusions are physically sensible: the faults that disturb the reactor
# temperature are mistaken for each other, and the slow
# fouling faults (6 and 9) end up in column 0, found late or not at all. A
# ten-minute horizon is simply too short for a fault that develops over an
# hour; a second tree with a longer horizon would be the remedy.
#
# .. rubric:: Take-away
#
# The tree chooses *which* variables to alarm and *where*, in one step, and
# its output can be checked by an engineer split by split. Its limits are
# proposals for rationalisation, with the evidence attached: the faults each
# limit separates and the number of occurrences behind it.
