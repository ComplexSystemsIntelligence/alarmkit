"""
How early can a fault be isolated?
==================================

Classifiers of the first :math:`k` alarms after a fault onset show how much
of the diagnosis the first alarms already carry — the first-out alarm alone,
the bag of the first alarms, or their order (n-grams).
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
