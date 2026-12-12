"""
Alarm suppression rules
=======================

An alarm that the preceding alarms predict with high confidence brings little
new information. Patterns whose last transition has a confidence of at least
0.8 become suppression rules; an annunciation is suppressed only when the
rule predicted it, so an unexpected alarm is always shown (thesis ch. 4.3.6).
Rules learned on the first half of the log are tested on the second half.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_suppression

res = ak.datasets.load_plant(days=28, state_based=True)
clean = ak.ChatterFilter().fit_transform(res.log).alarms_only()
train, test = ak.mlops.time_split(clean, 0.5)

# [snippet:rules]
miner = ak.MultiTemporalMiner(window="5min", min_support=0.02, min_confidence=0.0, max_length=3, max_duration=3600)
rules = ak.SuppressionRules(min_confidence=0.8, min_count=5, miner=miner).fit(train)
print(len(rules.rules_), "rules; examples:")
print(rules.rules_.sort_values("count", ascending=False).head(6)[["antecedent", "relation", "consequent",
                                                                   "transition_confidence", "count"]]
      .round(3).to_string(index=False))
rep = rules.report(test)
print(rep.head(10).round(3))
marked = rules.apply(test).to_frame()
print("suppressible share of the test annunciations:", round(marked["suppressed"].mean(), 3))
# [/snippet:rules]
plot_suppression(rep.head(15))
plt.tight_layout()
plt.show()

# %%
# How long to wait for the predicted alarm
# ----------------------------------------
# [snippet:times]
d = ak.patterns.transition_times(train, "R.L.HI", "SP.L.HI", window="30min")
print(len(d), "transitions; followed:", round(d.attrs["followed"], 2),
      "; median", d.median(), "s; 95 %:", d.quantile(0.95), "s")
print("lognormal fit: mu =", round(d.attrs["mu"], 2), "sigma =", round(d.attrs["sigma"], 2))
# [/snippet:times]
fig, ax = plt.subplots(figsize=(6, 2.8))
ax.hist(d / 60, bins=30, color="#285780")
ax.axvline(d.quantile(0.95) / 60, color="#D55E00", ls="--", lw=1)
ax.set_xlabel("minutes from the reactor level alarm to the separator level alarm")
ax.set_ylabel("transitions")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
plt.show()
