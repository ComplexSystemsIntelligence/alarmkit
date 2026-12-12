"""
The vinyl-acetate benchmark of the recurrent network
====================================================

The original data of Dörgő, Pigler and Abonyi (2018): 2200 alarm sequences
that follow eleven controller faults of the simulated vinyl-acetate process,
in three encodings and with or without the temporal predicates between the
events. The example repeats the questions of the paper with seven-fold
cross-validation: which encoding carries the most information, how many
events are needed, and whether the temporal predicates help.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, cross_val_score

import alarmkit as ak
from alarmkit.viz import BRAND, PALETTE

cv = StratifiedKFold(7, shuffle=True, random_state=0)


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
# How many events, and do the temporal predicates help?
# -----------------------------------------------------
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
# The alarms that matter
# ----------------------
# [snippet:importance]
eps = ak.datasets.load_vam_sequences("B", n_events=4)
model = lstm(4).fit(eps.sequences, eps.labels)
pc = ak.EmbeddingAnalysis(model).embedding_pca()
print(pc.sort_values("T2", ascending=False).head(6).round(2))
# [/snippet:importance]
