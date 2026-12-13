"""
Which floods keep coming back? Clustering floods into types
===========================================================

A plant does not have a hundred different floods. It has a handful of
situations that return, and each return looks a little different. Clustering
finds the situations: floods that are similar to each other are put into the
same group, and the alarms shared by most members of a group are its
*pattern*.

The result depends on what "similar" means. Three definitions are compared:

* ``jaccard``: the two floods contain the same alarms (order ignored),
* ``sw``: the same alarms in the same order (Smith–Waterman alignment),
* ``tsw``: the same alarms, in the same order, at the same time after the
  start of the flood.

The simulator knows the fault behind every flood, so the clusters can be
checked. The adjusted Rand index (ARI) is 1 when the clusters are exactly the
faults and 0 when the agreement is no better than chance.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 8,
   *Detecting, comparing and classifying alarm floods*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 8.4, `Clustering floods into recurring types <https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#sec-8-4>`__
"""

import matplotlib.pyplot as plt
from sklearn.metrics import adjusted_rand_score

import alarmkit as ak
from alarmkit.viz import plot_dendrogram, plot_heatmap

res = ak.datasets.load_plant(days=28, state_based=True)
log = ak.ChatterFilter().fit_transform(res.log)
eps = ak.flood_episodes(log, label="fault_id", unique=True)
eps = eps.filter(mask=[e.label != 0 for e in eps])

# %%
# Three similarities, three clusterings
# -------------------------------------
#
# Only the 83 floods with a fault behind them are used. The clustering tree is
# cut at a distance of 0.6: floods less than 40 % similar on average are not
# merged.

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
# The ranking is the opposite of what one might expect: **the more a
# similarity takes into account, the worse it recovers the faults.**
#
# * The set of alarms alone gives 15 clusters and an ARI of 0.87.
# * Adding the order gives 16 clusters and 0.73. The order of alarms that
#   arrive within seconds of each other is partly random, and the alignment
#   punishes it.
# * Adding the timing gives 49 clusters and 0.25. A large and a small
#   disturbance of the same kind unfold at different speeds, and the
#   time-weighted similarity treats them as different floods.
#
# This is a property of this plant, where the faults raise different alarms.
# Where several causes raise the *same* alarms in a different order, alignment
# is the measure that can tell them apart.
#
# The printed patterns are the output an alarm engineer works with. Cluster 0
# is the compressor trip: low suction pressure, low recycle flow, low motor
# current. Cluster 4 is the reflux pump trip, with five alarms of the column
# and the decanter. The patterns of clusters 1 to 3 are long and share most of
# their alarms: the feed valve fault produces several variants of one large
# flood.
#
# In the figure the floods are ordered by cluster. Dark squares on the
# diagonal of the left panel are groups of mutually similar floods; in the
# dendrogram on the right, the floods merged below the cut form a cluster.
#
# Alarms that occur together in many floods
# -----------------------------------------
#
# A second view needs no clustering: which *sets* of alarms occur in many
# floods?

# [snippet:itemsets]
sets = ak.floods.flood_itemsets(eps, min_support=0.15, max_size=4)
print(sets[sets["size"] >= 3].head(6).to_string(index=False))
# [/snippet:itemsets]

# %%
# The most frequent set of four is the high separator level, the high and low
# column bottom level and the low decanter level: together in a quarter of the
# floods. It is the level wave that follows a feed disturbance, the same chain
# found among the :ref:`suppression rules
# <sphx_glr_auto_examples_06_patterns_plot_03_suppression_rules.py>`. Four
# alarms that take part in every fourth flood, whatever its cause, are where
# flood reduction should start.
#
# Take-away
# ---------
#
# * Start with the simplest similarity (``jaccard``). Use alignment when
#   different causes share their alarms.
# * Without known causes, judge a clustering by its patterns: each should be
#   one recognisable situation.
# * Work through the clusters from the largest; its pattern lists the alarms
#   to rationalise.
