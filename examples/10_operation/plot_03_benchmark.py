"""
The benchmark suite and model cards
===================================

``mlops.benchmark`` runs the standard tasks of the package on a dataset with
a time split: load KPIs, nuisance reduction, suppression rules, next-alarm
prediction, fault isolation and flood classification. Three plant histories
show how stable the results are; a model card documents a deployed model.
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.viz import PALETTE

# [snippet:bench]
runs = []
for seed in (0, 1, 2):
    b = ak.mlops.benchmark(ak.datasets.load_plant(days=28, random_state=seed, state_based=True))
    runs.append(b.assign(seed=seed))
table = pd.concat(runs).groupby(["task", "method", "metric"])["value"].agg(["mean", "std"]).round(3)
print(table.to_string())
# [/snippet:bench]

# [snippet:card]
card = ak.ModelCard(name="suppression-rules-plant", task="alarm suppression",
                    data={"source": "PlantSimulator, 28 days, seed 0", "split": "time, 50/50"},
                    metrics={"suppressed_share": round(float(runs[0].query("metric == 'suppressed_share'")["value"].iloc[0]), 3)},
                    intended_use="decision support; rules are applied only after review by the safety engineer",
                    limitations="rules learned in one operating envelope; re-validate after any change of limits")
print(card.to_markdown()[:400])
# [/snippet:card]
sel = table.reset_index()
sel = sel[sel["metric"].isin(["top1", "top3", "accuracy", "suppressed_share", "reduction"])]
fig, ax = plt.subplots(figsize=(8, 3.6))
labels = sel["task"] + "\n" + sel["method"] + " " + sel["metric"]
ax.barh(range(len(sel)), sel["mean"], xerr=sel["std"], color=PALETTE[0])
ax.set_yticks(range(len(sel)), labels, fontsize=7)
ax.invert_yaxis()
ax.set_xlim(0, 1)
plt.tight_layout()
plt.show()
