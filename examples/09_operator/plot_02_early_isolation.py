"""
How early can a fault be named?
===============================

After a fault the alarms arrive one by one, and every alarm takes time. How
many alarms are needed before the fault can be named?

The experiment is simple: train a classifier on the first *k* alarms of each
fault sequence, for k = 1, 2, 3, 5, 8, 12, and measure the accuracy on faults
from a different simulation. Two descriptions of the first alarms are
compared:

* **bag**: which alarms occurred (order ignored),
* **ngram**: which alarms occurred, and which alarm directly followed
  which.

The classifier is a random forest. If the order of the alarms mattered, the
n-gram curve would lie above the bag curve.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 10,
   *Supporting the operator*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 10.2, `Isolating faults from the first alarms <https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#sec-10-2>`__
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.viz import PALETTE


def fault_sequences(res, horizon="15min"):
    log = ak.ChatterFilter().fit_transform(res.log).alarms_only()
    df = log.to_frame()
    seqs, labels = [], []
    for _, f in res.faults.iterrows():
        sub = df[(df["start"] >= f["start"]) & (df["start"] <= f["start"] + ak.to_timedelta(horizon))]
        if len(sub) >= 2:
            seqs.append(sub["alarm"].tolist())
            labels.append(int(f["fault_id"]))
    return ak.EpisodeSet.from_sequences(seqs, labels=labels)


train = fault_sequences(ak.datasets.load_plant(days=56, random_state=0, state_based=True))
test = fault_sequences(ak.datasets.load_plant(days=28, random_state=3, state_based=True))

# %%
# Accuracy against the number of alarms
# -------------------------------------
#
# The second print lists the alarms the five-alarm classifier relies on most.

# [snippet:early]
rows = []
for k in (1, 2, 3, 5, 8, 12):
    for rep in ("bag", "ngram"):
        clf = ak.AlarmFaultClassifier(representation=rep, first_k=k).fit(train, train.labels)
        rows.append({"first_k": k, "representation": rep, "accuracy": clf.score(test, test.labels)})
res = pd.DataFrame(rows).pivot(index="first_k", columns="representation", values="accuracy")
print(res.round(3))
imp = ak.AlarmFaultClassifier(first_k=5).fit(train, train.labels).feature_importance().head(8)
print(imp.round(3))
# [/snippet:early]
ax = res.plot(marker="o", color=PALETTE[:2], figsize=(6, 3.2))
ax.set_xlabel("number of first alarms used")
ax.set_ylabel("accuracy on unseen faults")
ax.set_ylim(0, 1)
plt.tight_layout()
plt.show()

# %%
# The curve rises steeply and then flattens:
#
# * **one alarm: 67 %.** Two faults out of three announce themselves with a
#   characteristic first alarm.
# * **two alarms: 86 %, five: 92 %, eight: 94 %.** After that, nothing.
# * **Order adds one point** at two and three alarms and nothing later.
#
# In this plant the first alarm of a fault arrives a median 40 seconds after
# the fault, the fifth after about four minutes. So a suggestion that is right
# nine times out of ten is available four minutes into the upset, while the
# flood is still building.
#
# The most important alarms are the coolant, preheater and reactor high-high
# temperature alarms. They are the entry points of the faults of the reaction
# section, which share most of their later alarms; the classifier leans on
# whatever tells them apart at the start.
#
# Take-away
# ---------
#
# * Measure the accuracy as a function of the number of alarms; this curve,
#   together with the timing of the alarms, says what decision support is
#   possible.
# * If one alarm already gives a good accuracy, a first-out display is worth
#   having. If the curve is flat and low, the alarms do not identify the
#   faults, and no classifier will help; improve the alarms
#   (:ref:`limit design <sphx_glr_auto_examples_04_design_plot_02_limit_tree.py>`).
# * Compare with the recurrent network on the same data
#   (:ref:`LSTM <sphx_glr_auto_examples_08_prediction_plot_03_lstm.py>`).
