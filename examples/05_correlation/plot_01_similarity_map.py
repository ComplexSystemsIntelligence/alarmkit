"""
Which alarms belong together? Similarity maps, clusters and embeddings
======================================================================

Two alarms that are always active together tell the operator the same thing
twice. Finding such alarms is the first step of rationalisation, and it needs
only the alarm log.

The idea is simple. Cut time into one-minute bins and mark, for every alarm,
the bins in which it is active. Two alarms are similar if their marks
coincide. The *Jaccard* coefficient is the number of bins in which both are
active divided by the number in which at least one is; 1 means identical
activity, 0 means never together.

The example

1. computes the similarity of all alarm pairs and groups the alarms by
   hierarchical clustering (the alarm similarity colour map, ASCM),
2. compares four similarity coefficients and measures the delay between two
   related alarms,
3. learns an embedding that finds alarms with the same *context*, even when
   they are never active together.

The log is cleaned with the chatter filter first; a chattering alarm would be
similar to everything.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 6,
   *Finding related alarms and the paths of propagation*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 6.1, `Similarity of alarm activity <https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#sec-6-1>`__
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_similarity_map

res = ak.datasets.load_plant(days=28)
log = ak.ChatterFilter().fit_transform(res.log)

# %%
# Similarity matrix and groups
# ----------------------------
#
# ``dilate=1`` extends every activity by one bin on each side, so that two
# alarms raised a few seconds apart on different sensors still coincide.
# ``AlarmClusterer`` cuts the clustering tree at a similarity of 0.4.
# ``redundant_pairs`` lists the most similar pairs.

# [snippet:ascm]
S = ak.alarm_similarity(log, freq="1min", mode="active", method="jaccard", dilate=1, min_count=10)
cl = ak.AlarmClusterer(method="jaccard", threshold=0.4, min_count=10).fit(log)
print(len(S), "alarms;", len(cl.groups_), "groups, the largest:")
for g in cl.groups_[:4]:
    print("  ", g)
print(ak.correlation.redundant_pairs(log, threshold=0.6, min_count=10).head(5).round(2).to_string(index=False))
# [/snippet:ascm]
plot_similarity_map(S)

# %%
# Of the 56 alarms with at least ten activations, ten groups have more than
# one member. Reading the largest ones against the flowsheet:
#
# * Six **low** temperature, pressure and composition alarms of the reactor,
#   the cooler and the separator move together: when the reaction section
#   cools down, all of them follow. One cause, six alarms.
# * The compressor group (low motor current, low-low suction pressure, low
#   temperature, low recycle flow) is the signature of a compressor trip. Its
#   two closest members coincide in 89 % of their active intervals: a trip
#   *always* raises both, so the second adds nothing.
# * The high alarms of the cooler outlet and the separator form the third
#   group; one of them was configured as a duplicate on purpose.
#
# In the map, the alarms are ordered so that the members of a group are
# neighbours, and each group appears as a dark square on the diagonal. Dark
# cells away from the diagonal are relations *between* groups.
#
# Four coefficients, one ranking
# ------------------------------
#
# Different coefficients put the same pairs on different scales. The lagged
# correlation shifts one alarm in time against the other and reports the shift
# with the highest correlation.

# [snippet:measures]
for meth in ("jaccard", "sorgenfrei", "ochiai", "phi"):
    Sm = ak.alarm_similarity(log, method=meth, dilate=1, min_count=10)
    print(f"{meth:11s} CL.T.HI~SP.T.HI = {Sm.loc['CL.T.HI', 'SP.T.HI']:.2f}   R.T.HI~R.P.HI = {Sm.loc['R.T.HI', 'R.P.HI']:.2f}")
lag = ak.correlation.lagged_correlation(log, "R.T.HI", "R.P.HI", freq="30s", max_lag=20)
print("best lag of R.P.HI after R.T.HI:", lag.idxmax() * 30, "s")
# [/snippet:measures]
plt.tight_layout()
plt.show()

# %%
# All four coefficients agree that the cooler/separator pair is closer than
# the reactor temperature/pressure pair, but the numbers differ: 0.60 against
# 0.77 for the same pair. **A threshold chosen for one coefficient cannot be
# used with another.** Jaccard is the strictest and the easiest to explain to
# a rationalisation team.
#
# The pressure alarm follows the temperature alarm with a typical delay of 210
# seconds. This is physics: the temperature raises the vapour pressure of the
# reactor content. The two alarms are therefore *consequential*, not
# redundant, and the remedy is different: the pressure alarm could be
# suppressed for a few minutes while the temperature alarm is active, but not
# removed.
#
# Alarms that share a context
# ---------------------------
#
# The high and the high-high alarm of one variable are rarely *raised* at the
# same moment, and alarms of alternative fault paths never meet at all. An
# embedding, the technique behind word vectors in language models, places two
# alarms close to each other when they have the same *neighbours* in the
# traces.

# [snippet:embedding]
traces = log.alarms_only().segment("60s", min_events=2)
emb = ak.correlation.AlarmEmbedding(n_components=8, window=3, min_count=10).fit(traces)
for a in ("R.T.HI", "K.P.LL", "CO.RF.LO"):
    print(a, "->", [(b, round(v, 2)) for b, v in emb.most_similar(a, 3)])
# [/snippet:embedding]

# %%
# The nearest neighbours make sense: for the reactor high temperature its own
# high-high alarm, the coolant temperature and the reactor pressure; for the
# low-low suction pressure the other alarms of a compressor trip; for the low
# reflux the column and decanter alarms of a reflux pump failure.
#
# .. rubric:: Take-away
#
# Similarity analysis turns thousands of annunciations into a short list of
# groups that a team can review in one meeting. A group is evidence, not a
# decision: check the delay between its members to tell duplicates (remove or
# group) from consequences (suppress dynamically), and check the safety
# documentation before removing anything.
