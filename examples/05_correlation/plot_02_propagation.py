"""
Where do disturbances travel? The propagation network of production units
=========================================================================

Similarity is symmetric: it says that two alarms belong together, not which
one comes first. Propagation has a direction. If alarms of the cooler are
regularly followed by alarms of the separator, and rarely the other way round,
the disturbance travels from the cooler to the separator.

The example counts, for every pair of production units, how often an alarm of
the first is followed within a minute by an alarm of the second. Three
quantities describe each pair:

* **confidence**: the share of the alarms of the first unit that are followed
  by the second;
* **lift**: the confidence divided by what chance alone would give. A busy
  unit follows everything; lift 1 means "no more often than by chance";
* **directionality**: confidence of one direction minus the other.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 6,
   *Finding related alarms and the paths of propagation*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 6.2, `Networks of propagation <https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#sec-6-2>`__
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_heatmap, plot_network

res = ak.datasets.load_plant(days=28)
log = ak.ChatterFilter().fit_transform(res.log).alarms_only()

# %%
# Building the network
# --------------------
#
# The alarms are aggregated to production units with the plant hierarchy. An
# edge needs at least five transitions, a confidence of 2 % and a lift of 2:
# the transition must be at least twice as frequent as chance.

# [snippet:network]
net = ak.PropagationNetwork(window="60s", hierarchy=res.hierarchy, level="punit", min_count=5,
                            min_confidence=0.02, min_lift=2.0).fit(log)
print(net.edges_.head(8).round(3).to_string(index=False))
print(net.centrality()[["pagerank", "betweenness", "source_score"]].round(3).head(6))
# [/snippet:network]

# %%
# **Edges.** The strongest edge is Cooler -> Separator: 53 % of the cooler
# alarms are followed by a separator alarm within a minute, 23 times more
# often than chance, and the directionality of 0.46 says the reverse almost
# never happens. Reactor -> Separator and Decanter -> Column are also far
# above chance. Separator -> Reboiler has many transitions (194) but a lift of
# only 2.6: the reboiler alarms so often that it follows almost anything.
# Without the lift this edge would have dominated the network.
#
# **Centrality.** PageRank ranks the reboiler first, the unit where
# disturbances *arrive*: every path through the column ends there. The source
# score is negative for the reboiler and the separator (they follow more than
# they precede) and positive for the preheater, where disturbances *start*. To
# find root causes, look at the sources, not at the hubs.
#
# Matrix and network
# ------------------

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
plot_heatmap(net.matrix("directionality"), ax=axes[0], diverging=True, label="directionality")
plot_network(net, ax=axes[1], layout="circular")
fig.tight_layout()
plt.show()

# %%
# Left: directionality as a matrix; blue cells mean that the row unit precedes
# the column unit. Right: the network after the chance correction, node size
# proportional to the number of alarms. The picture reproduces the flowsheet:
# reaction section -> separation -> column -> reboiler, without the method
# knowing anything about the piping.
#
# .. rubric:: Take-away
#
# A propagation network built on production units is small enough to check
# against the flowsheet, and the check works in both directions: agreement
# gives confidence in the data, and an edge the flowsheet does not explain is
# worth an engineer's question. The first unit of a path is the place for a
# first-out alarm.
