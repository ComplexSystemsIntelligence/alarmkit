"""
Beyond single limits: multivariate alarms and mode-based limits
===============================================================

Fixed limits on single variables fail in two typical situations.

* **Coupled variables.** The normal operating region of a plant is not a box.
  A fault can break the usual relation between two variables while each of
  them stays inside its own limits.
* **Operating modes.** When the plant changes throughput or grade, limits set
  for one mode raise alarms that are normal for the other.

The example shows a remedy for each: a PCA-based alarm on Hotelling's T² and
the Q statistic, and limits that follow the operating mode.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 5,
   *Designing informative alarms*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 5.3, `Multivariate and state-based alarms <https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#sec-5-3>`__
"""

import matplotlib.pyplot as plt
import numpy as np

import alarmkit as ak
from alarmkit.viz import BRAND, PALETTE

res = ak.datasets.load_plant(days=28)
X, lab = res.X, res.labels

# %%
# A multivariate alarm
# --------------------
#
# ``PCAAlarm`` learns the correlation structure of *normal* data. T² measures
# how far a sample is from the centre of normal operation along the usual
# directions of variation; Q measures how far it is from the model plane, that
# is, how strongly the usual relations between the variables are broken. The
# model is fitted on the normal samples of the first week and tested on the
# following three.

# [snippet:pca]
train = X[(lab == 0) & (X.index < "2025-03-10")]
pca = ak.PCAAlarm(n_components=0.9, alpha=0.995).fit(train)
test = X[X.index >= "2025-03-10"]
alarm = pca.predict(test)
tl = lab[test.index].to_numpy()
print(pca.k_, "components; FAR", round(alarm[tl == 0].mean(), 3), " detection in faults", round(alarm[tl != 0].mean(), 3))
# [/snippet:pca]

# %%
# Eighteen components explain 90 % of the variance. The two statistics
# together raise an alarm in 65 % of the faulty samples, without any knowledge
# of the faults, and in 6.9 % of the normal samples, far more than the 0.5 %
# that the confidence level of 99.5 % promises.
#
# The gap between the promised and the observed false alarm rate is the
# important result. The control limits are valid for data that look like the
# training data, and one week does not contain every operating mode and
# setpoint the plant visits later. A multivariate model must be trained on
# data that cover the whole normal envelope, or be combined with the mode-
# based idea below.
#
# Two days of T² and Q
# --------------------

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
# Logarithmic axes; the dashed lines are the control limits and the shaded
# periods are the faults. Most faults lift one or both statistics above the
# limit by orders of magnitude, and both fall back when the fault ends.
#
# Mode-based limits
# -----------------
#
# The four worst bad actors of the plant are the flow and level alarms of the
# feed section, which follow the throughput. ``ModeBasedLimits`` places the
# limits at quantiles of the normal data *of each mode* and applies the limits
# of the mode the plant is in.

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

# %%
# The fixed limits raised 9,869 annunciations in four weeks on these four
# variables, which is 30 % of the alarm load of the whole plant. The mode-
# based limits raise 21: sixteen low-flow alarms of the feed tank and five of
# the mixer, the alarms of the stuck feed valve. Nothing informative was lost;
# the alarms that remain are the ones that mean something.
#
# .. rubric:: Take-away
#
# No timer or filter could have fixed these alarms (see the delay what-if
# example): their limits were in the wrong place for two of the three
# operating modes. When the bad-actor list shows the high *and* the low alarm
# of the same variable, look for an operating mode first.
