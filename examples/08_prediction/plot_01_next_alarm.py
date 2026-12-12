"""
What comes next?
================

Two transparent predictors of the next alarm: a variable-order Markov model,
and the parameter-free progression predictor that aligns the running
sequence to a compressed library of past episodes (Bántay et al., 2023) and
returns the continuation of the best matches, several steps ahead.
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.prediction import next_event_dataset, top_k_accuracy
from alarmkit.viz import PALETTE

alk = ak.datasets.load_alkylation()
traces = alk.episodes(by="trace", min_events=2)
n = int(0.7 * len(traces))
train, test = traces[:n], traces[n:]

# [snippet:predict]
Xte, yte = next_event_dataset(test, max_prefix=10, dedupe=True)
Xtr, ytr = next_event_dataset(train, max_prefix=10, dedupe=True)
rows = []
for name, model in (("Markov order 1", ak.NextAlarmPredictor(max_order=1, dedupe=True)),
                    ("Markov order 3", ak.NextAlarmPredictor(max_order=3, dedupe=True)),
                    ("Progression", ak.ProgressionPredictor())):
    model.fit(train) if name == "Progression" else model.fit(Xtr, ytr)
    P = model.predict_proba(Xte)
    acc = {f"top{k}": top_k_accuracy(model, Xte, yte, k, proba=P) for k in (1, 3, 5)}
    rows.append({"model": name, **acc})
print(pd.DataFrame(rows).round(3).to_string(index=False))
# [/snippet:predict]

# %%
# A predicted progression
# -----------------------
# [snippet:progression]
pp = ak.ProgressionPredictor(horizon=4).fit(train)
prefix = test[5].states[:3]
print("observed:", prefix)
cont = pp.continuation(prefix)                  # alarms expected in the next steps
print(cont.groupby("step").head(2).round(2).to_string(index=False))
# [/snippet:progression]
d = pd.DataFrame(rows).set_index("model")
ax = d.plot.bar(color=PALETTE[:3], figsize=(6, 3.2), rot=0)
ax.set_ylabel("accuracy")
ax.set_ylim(0, 1)
plt.tight_layout()
plt.show()
