"""
Classifying floods, early and open-set
======================================

During a flood the operator wants to know which past situation it resembles.
A nearest-neighbour classifier on the alignment similarity answers from the
first alarms; with an "unknown" threshold it does not force a new situation
into a known class.
"""

import matplotlib.pyplot as plt
import numpy as np

import alarmkit as ak
from alarmkit.viz import plot_accuracy_curve

res = ak.datasets.load_plant(days=56, state_based=True)
log = ak.ChatterFilter().fit_transform(res.log)
eps = ak.flood_episodes(log, label="fault_id", unique=True)
eps = eps.filter(mask=[e.label != 0 for e in eps])
n = len(eps) // 2
train, test = eps[:n], eps[n:]
test = test.filter(mask=[e.label in set(train.labels) for e in test])

# [snippet:classify]
for method in ("jaccard", "tfidf", "sw", "tsw"):
    clf = ak.FloodClassifier(method=method, n_neighbors=1).fit(train, train.labels)
    print(f"{method:8s} accuracy {clf.score(test, test.labels):.2f}")
# [/snippet:classify]

# %%
# Early classification and the unknown class
# ------------------------------------------
# [snippet:early]
curves = {}
for method in ("jaccard", "sw"):
    early = ak.EarlyFloodClassifier(ak.FloodClassifier(method=method, n_neighbors=1)).fit(train, train.labels)
    curves[method] = early.accuracy_curve(test, test.labels, n_alarms=[1, 2, 3, 4, 6, 8, 12, 20])
print(curves["sw"].round(2).to_string(index=False))
held_out = 3                                         # pretend fault 3 was never seen
known = train.filter(mask=[e.label != held_out for e in train])
is_new = np.array([e.label == held_out for e in test])
for thr in (0.4, 0.5, 0.6, 0.7):
    clf = ak.FloodClassifier(method="jaccard", n_neighbors=1, unknown_threshold=thr)
    pred = clf.fit(known, known.labels).predict(test)
    new, old = np.mean(pred[is_new] == "unknown"), np.mean(pred[~is_new] == "unknown")
    print(f"threshold {thr}: new fault flagged unknown {new:.2f}, known floods flagged unknown {old:.2f}")
# [/snippet:early]
plot_accuracy_curve(curves, x="n_alarms")
plt.tight_layout()
plt.show()
