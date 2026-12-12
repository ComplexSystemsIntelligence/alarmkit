"""
How malfunctions spread: the propagation network
================================================

Counting which alarms follow which within a minute, at the level of the
production units, gives a directed network of the spill-over of
malfunctions (thesis ch. 5). The dependency and directionality measures
separate one-way influence from mutual coincidence; PageRank marks the units
where alarm cascades end, betweenness the units they pass through. Frequent
units follow everything by chance, so edges are kept only when the confidence
is at least twice its value under independence (``min_lift``).
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_heatmap, plot_network

res = ak.datasets.load_plant(days=28)
log = ak.ChatterFilter().fit_transform(res.log).alarms_only()

# [snippet:network]
net = ak.PropagationNetwork(window="60s", hierarchy=res.hierarchy, level="punit", min_count=5,
                            min_confidence=0.02, min_lift=2.0).fit(log)
print(net.edges_.head(8).round(3).to_string(index=False))
print(net.centrality()[["pagerank", "betweenness", "source_score"]].round(3).head(6))
# [/snippet:network]

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
plot_heatmap(net.matrix("directionality"), ax=axes[0], diverging=True, label="directionality")
plot_network(net, ax=axes[1], layout="circular")
fig.tight_layout()
plt.show()
