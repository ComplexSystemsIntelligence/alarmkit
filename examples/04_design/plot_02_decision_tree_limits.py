"""
Informative alarm limits from a decision tree
=============================================

If the alarms are meant to point to faults, the limits should be placed
where they separate the faults from normal operation and from each other.
A decision tree trained on the extrema of the variables after each fault
chooses the variables to alarm and their limits in one step (Dörgő,
Palazoglu & Abonyi, 2021); online, the extrema over a sliding window feed the
same tree, which becomes an alarm-based fault identification rule.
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

# [snippet:train]
S, y = extrema_dataset(res.X, res.labels.to_numpy(), horizon=120, normal_window=120,   # 10 min after onset
                      normal_samples=600)
tree = ak.AlarmLimitTree(max_depth=6, min_samples_leaf=2, random_state=0)
print("10-fold CV accuracy:", cross_val_score(tree, S, y, cv=10).mean().round(3))
tree.fit(S, y)
print(tree.n_alarms_, "alarms are needed:")
print(tree.alarm_limits_[["variable", "condition", "limit", "samples"]].round(2).to_string(index=False))
# [/snippet:train]

plot_alarm_tree(tree, max_depth=3, class_names={0: "normal"} | {f: f"F{f}" for f in tree.classes_ if f != 0})

# %%
# Online fault identification with a sliding window
# --------------------------------------------------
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
plot_confusion(first[:, 0].astype(int), first[:, 1].astype(int), labels=list(range(0, 12)))
plt.tight_layout()
plt.show()
