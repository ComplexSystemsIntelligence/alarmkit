"""
Multivariate and state-based alarms
===================================

Two remedies for alarms that univariate fixed limits handle badly: a
PCA-based alarm on Hotelling's :math:`T^2` and the residual :math:`Q` watches
the correlation structure of many variables at once, and mode-dependent
limits follow the operating point, so that a change of throughput no longer
raises a burst of alarms that are normal for the new mode.
"""

import matplotlib.pyplot as plt
import numpy as np

import alarmkit as ak
from alarmkit.viz import BRAND, PALETTE

res = ak.datasets.load_plant(days=28)
X, lab = res.X, res.labels

# [snippet:pca]
train = X[(lab == 0) & (X.index < "2025-03-10")]
pca = ak.PCAAlarm(n_components=0.9, alpha=0.995).fit(train)
test = X[X.index >= "2025-03-10"]
alarm = pca.predict(test)
tl = lab[test.index].to_numpy()
print(pca.k_, "components; FAR", round(alarm[tl == 0].mean(), 3), " detection in faults", round(alarm[tl != 0].mean(), 3))
# [/snippet:pca]

day = test.loc["2025-03-12":"2025-03-13"]
st = pca.statistics(day)
fig, axes = plt.subplots(2, 1, figsize=(9, 4.5), sharex=True)
for ax, s, lim in ((axes[0], "T2", pca.t2_limit_), (axes[1], "Q", pca.q_limit_)):
    ax.plot(st.index, st[s], color=BRAND, lw=0.6)
    ax.axhline(lim, color=PALETTE[1], ls="--", lw=1)
    ax.set_yscale("log")
    ax.set_ylabel(s)
    ab = (lab[day.index] != 0).to_numpy()
    ax.fill_between(day.index, 0, 1, where=ab, color=PALETTE[3], alpha=0.25, transform=ax.get_xaxis_transform(), lw=0)
fig.tight_layout()

# %%
# Mode-based limits
# -----------------
# [snippet:modes]
cols = ["FT.F", "MX.F", "FT.L", "R.L"]
normal = (lab == 0).to_numpy()
mb = ak.ModeBasedLimits(quantile=0.9995, margin=0.3).fit(X.loc[normal, cols], res.modes[normal])
fixed = res.log.filter(tags=cols)
state_based = mb.apply(X[cols], res.modes)
print("fixed limits:", len(fixed.alarms_only()), "annunciations;  mode-based:", len(state_based))
print(fixed.to_frame()["alarm"].value_counts().head(4).to_dict())
print(state_based.to_frame()["alarm"].value_counts().head(4).to_dict())
# [/snippet:modes]
_ = np.nan
plt.show()
