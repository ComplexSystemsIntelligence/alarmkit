"""
Transfer entropy of binary alarm sequences
==========================================

Transfer entropy measures how much the past of one alarm reduces the
uncertainty of another beyond what that alarm's own past tells (Hu et al.,
2016). Circularly shifted surrogates give a significance level.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_heatmap

res = ak.datasets.load_plant(days=28)
log = ak.ChatterFilter().fit_transform(res.log)

# [snippet:te]
alarms = ["R.CWT.HI", "R.T.HI", "R.P.HI", "SP.T.HI", "SP.P.HI", "CL.T.HI", "K.T.HI"]
te = ak.causality.transfer_entropy_matrix(log, alarms, freq="30s", mode="active", k=2, lag=2, n_surrogates=19)
print(te.head(8).round(4).to_string(index=False))
# [/snippet:te]
M = te.pivot(index="source", columns="target", values="te").loc[alarms, alarms].fillna(0)
plot_heatmap(M, annotate=True, fmt="{:.3f}", label="transfer entropy (bits)")
plt.tight_layout()
plt.show()

# %%
# The linear view: Granger causality of the process variables
# -----------------------------------------------------------
# [snippet:granger]
X = res.X[["R.CWT", "R.T", "R.P", "CL.T", "SP.T", "SP.P"]]
g = ak.causality.granger_matrix(X, order=2, step=12)           # one-minute sampling
print(g.head(6).round(3).to_string(index=False))
# [/snippet:granger]
