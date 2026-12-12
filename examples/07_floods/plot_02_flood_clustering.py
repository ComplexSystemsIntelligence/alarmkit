"""
Clustering floods
=================

Hierarchical clustering on the alignment similarity groups floods with the
same root cause; the consensus pattern of a cluster is the alarm chain that
its floods share. The adjusted Rand index compares the clusters with the
true faults of the simulator.
"""

import matplotlib.pyplot as plt
from sklearn.metrics import adjusted_rand_score

import alarmkit as ak
from alarmkit.viz import plot_dendrogram, plot_heatmap

res = ak.datasets.load_plant(days=28, state_based=True)
log = ak.ChatterFilter().fit_transform(res.log)
eps = ak.flood_episodes(log, label="fault_id", unique=True)
eps = eps.filter(mask=[e.label != 0 for e in eps])

# [snippet:cluster]
for method in ("jaccard", "sw", "tsw"):
    fc = ak.FloodClusterer(method=method, distance_threshold=0.6).fit(eps)
    print(f"{method:8s} clusters={len(set(fc.labels_)):3d}  ARI={adjusted_rand_score(eps.labels, fc.labels_):.2f}")
fc = ak.FloodClusterer(method="sw", distance_threshold=0.6).fit(eps)
for c, pat in list(fc.patterns_.items())[:5]:
    members = [eps.labels[i] for i in range(len(eps)) if fc.labels_[i] == c]
    print(c, "faults", sorted({int(m) for m in members}), "pattern", pat)
# [/snippet:cluster]

import pandas as pd  # noqa: E402

order = sorted(range(len(eps)), key=lambda i: (fc.labels_[i], str(eps.labels[i])))
S = pd.DataFrame(fc.similarity_, index=[f"F{lab}" for lab in eps.labels], columns=[f"F{lab}" for lab in eps.labels])
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
plot_heatmap(S.iloc[order, order], ax=axes[0], vmin=0, vmax=1, label="alignment similarity")
plot_dendrogram(fc.linkage_, [f"F{lab}" for lab in eps.labels], ax=axes[1], color_threshold=0.6)
fig.tight_layout()
plt.show()

# %%
# Alarms that occur together in many floods
# -----------------------------------------
# [snippet:itemsets]
sets = ak.floods.flood_itemsets(eps, min_support=0.15, max_size=4)
print(sets[sets["size"] >= 3].head(6).to_string(index=False))
# [/snippet:itemsets]
