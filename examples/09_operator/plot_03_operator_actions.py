"""
Alarms and operator actions
===========================

The alkylation log records what the operators did. A process map of alarms
and actions shows which alarms are answered and how; the actionability of
each alarm measures whether it requires a response at all; and a simple
recommender suggests the action that operators took in similar situations
(Bántay, Dörgő & Abonyi, 2022).
"""

import matplotlib.pyplot as plt
import numpy as np

import alarmkit as ak
from alarmkit.viz import plot_process

alk = ak.datasets.load_alkylation()

# [snippet:map]
pm = ak.operator.process_map(alk, window="5min", min_count=10)
e = pm["edges"]
print(e[(e.source_kind == "alarm") & (e.target_kind == "action")].head(8).round(2).to_string(index=False))
# [/snippet:map]
plot_process(e, top_edges=30)

# %%
# Recommending actions
# --------------------
# [snippet:recommend]
train, test = ak.mlops.time_split(alk, 0.7)
rec = ak.ActionRecommender(window="15min").fit(train)
Xte, yte, _ = rec.contexts(test)
keep = [i for i, x in enumerate(Xte) if x]                   # actions preceded by alarms
P = rec.predict_proba([Xte[i] for i in keep])
top3 = np.argsort(-P, axis=1)[:, :3]
hit = [rec.classes_.tolist().index(yte[i]) in top3[j] if yte[i] in rec.classes_ else False for j, i in enumerate(keep)]
print(len(keep), "actions with alarm context; top-3 hit rate", round(float(np.mean(hit)), 3))
print(rec.recommend(["A235"], k=3).round(3).to_string(index=False))
# [/snippet:recommend]
plt.show()
