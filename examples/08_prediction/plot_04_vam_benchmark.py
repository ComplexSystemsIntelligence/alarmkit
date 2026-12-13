"""
The recurrent network on its original benchmark
===============================================

The recurrent classifier was proposed on a simulated vinyl-acetate plant. The
package ships the original data: 2200 sequences, 200 for each of eleven
faults. The example repeats the three questions of the paper (Dörgő, Pigler
and Abonyi, 2018) with seven-fold cross-validation.

1. **Which events should the sequence contain?** Encoding A: alarms only.
   B: alarms and the warnings that precede them. C: also the returns to the
   normal range.
2. **Do the temporal relations help?** With them, the sequence also says
   whether an event happened before, during or overlapping the next one.
3. **How many events are needed?**

A random forest on the set of the same events answers a fourth question that
the paper did not ask: is a sequence model needed at all?

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 9,
   *Predicting alarms*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 9.7, `The network on its original benchmark <https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#sec-9-7>`__
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, cross_val_score

import alarmkit as ak
from alarmkit.viz import BRAND, PALETTE

cv = StratifiedKFold(7, shuffle=True, random_state=0)

# %%
# Three encodings
# ---------------
#
# Five events with their relations give sequences of nine symbols. The network
# has 11 LSTM units, as in the paper.

# [snippet:encodings]
def lstm(length):
    return ak.LSTMSequenceClassifier(embedding_dim=4, n_units=11, max_len=length, epochs=300, learning_rate=0.02,
                                     validation_fraction=0.1, patience=30, random_state=0)


scores = {}
for name in ("A", "B", "C"):                      # alarms / alarms + warnings / + normal range
    eps = ak.datasets.load_vam_sequences(name, relations=True, n_events=5)
    scores[name] = cross_val_score(lstm(9), eps.sequences, np.array(eps.labels), cv=cv)
print(pd.DataFrame(scores).agg(["mean", "std"]).round(3))
# [/snippet:encodings]

# %%
# Encoding B is the best with 92.7 %, A reaches 87.7 % and C 86.2 %. Warnings
# come earlier than alarms and add information. The normal-range events add
# symbols without adding information, and the accuracy falls. More detail in
# the input is not always better. The paper reported about 91 % for encoding
# B.
#
# How many events, and do the temporal relations help?
# ----------------------------------------------------

# [snippet:events]
rows = []
for k in (1, 2, 3, 4, 5, 6):
    for rel in (True, False):
        eps = ak.datasets.load_vam_sequences("B", relations=rel, n_events=k)
        acc = cross_val_score(lstm(2 * k - 1 if rel else k), eps.sequences, np.array(eps.labels), cv=cv)
        rows.append({"events": k, "predicates": rel, "accuracy": acc.mean(), "std": acc.std()})
    eps = ak.datasets.load_vam_sequences("B", n_events=k)
    rf = cross_val_score(ak.AlarmFaultClassifier(first_k=k), eps.sequences, np.array(eps.labels), cv=cv)
    rows.append({"events": k, "predicates": "forest", "accuracy": rf.mean(), "std": rf.std()})
res = pd.DataFrame(rows)
print(res.pivot(index="events", columns="predicates", values="accuracy").round(3))
# [/snippet:events]

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
axes[0].boxplot([scores[k] for k in scores], tick_labels=["A: alarms", "B: + warnings", "C: + normal range"],
                medianprops={"color": PALETTE[1]})
axes[0].set_ylabel("accuracy (7-fold CV)")
for key, lab, col in ((True, "LSTM, with predicates", BRAND), (False, "LSTM, events only", PALETTE[1]),
                      ("forest", "random forest, bag of events", PALETTE[2])):
    d = res[res["predicates"].astype(str) == str(key)]
    axes[1].errorbar(d["events"], d["accuracy"], yerr=d["std"], marker="o", ms=3, lw=1.2, capsize=2, color=col, label=lab)
axes[1].set_xlabel("number of events used")
axes[1].set_ylabel("accuracy (7-fold CV)")
axes[1].legend(frameon=False, fontsize=7)
for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
plt.show()

# %%
# The table and the right panel give three answers.
#
# * **One event is almost enough**: 87 % with the first event, 91 % with two,
#   92 % with three, and no gain afterwards. In this plant each fault enters
#   the alarm system through its own door.
# * **The temporal relations change nothing**: the curves with and without
#   them coincide within their error bars.
# * **The random forest equals the network** at every length.
#
# So on this benchmark the fault is decided by *which* events come first, and
# neither order nor timing matters. The recurrent network is not wrong, only
# unnecessary for classification here.
#
# The alarms that matter
# ----------------------
#
# What the network offers beyond the label is its embedding. Hotelling's T² of
# the embedding vectors measures how far an alarm lies from the bulk; the
# alarms with the largest values are the most characteristic ones.

# [snippet:importance]
eps = ak.datasets.load_vam_sequences("B", n_events=4)
model = lstm(4).fit(eps.sequences, eps.labels)
pc = ak.EmbeddingAnalysis(model).embedding_pca()
print(pc.sort_values("T2", ascending=False).head(6).round(2))
# [/snippet:importance]

# %%
# The list is led by alarms that are the first event of one specific fault;
# the high temperature alarm of the circulation stream, which the paper names
# among its characteristic alarms, is among them.
#
# Take-away
# ---------
#
# * Include warnings in the sequences; leave out events that only say "back
#   to normal".
# * Check on your own data whether order and timing matter by comparing with
#   a bag-of-events classifier. If they do not, use the simpler model for
#   classification and keep the network for what its embedding reveals.
