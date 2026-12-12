"""
Correlated and redundant alarms
===============================

Alarms that are active at the same time are candidates for grouping or
removal. The similarity of their binary sequences, ordered by hierarchical
clustering, gives the alarm similarity colour map (ASCM) of Kondaveeti et
al.; groups and redundant pairs are read from it.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_similarity_map

res = ak.datasets.load_plant(days=28)
log = ak.ChatterFilter().fit_transform(res.log)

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
# Measures and occurrence delays
# ------------------------------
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
# Alarms that share a context
# ---------------------------
# An embedding learned from the traces places alarms with the same neighbours
# close to each other, even when they are never active together.

# [snippet:embedding]
traces = log.alarms_only().segment("60s", min_events=2)
emb = ak.correlation.AlarmEmbedding(n_components=8, window=3, min_count=10).fit(traces)
for a in ("R.T.HI", "K.P.LL", "CO.RF.LO"):
    print(a, "->", [(b, round(v, 2)) for b, v in emb.most_similar(a, 3)])
# [/snippet:embedding]
