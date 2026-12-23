> If the separator level alarm follows the reactor level alarm nine times out of ten, the tenth-to-be announcement tells the operator nothing new.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_03_suppression_rules.html

# Which alarms can be predicted, and safely suppressed?

If the separator level alarm follows the reactor level alarm nine times out of ten, the tenth-to-be announcement tells the operator nothing new. A *suppression rule* is a frequent sequence whose last step has a high transition confidence:

antecedent chain => consequent alarm (confidence >= 0.8)

Two properties keep the scheme safe. An alarm is marked only when a rule *predicted* it, so the same alarm arriving on its own is always shown. And only the consequence is marked, never the first alarm of a chain.

A rule is a prediction, and a prediction must be tested on data it has not seen. The rules are learned on the first two weeks and applied to the last two.

In the book

The method, its parameters and the reading of the results are explained in Chapter 7, *Mining temporal patterns and suppressing predictable alarms*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 7.6, [Suppression rules](https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#sec-7-6)

```Python
import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import [plot_suppression](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_suppression.html#alarmkit.viz.plot_suppression)

res = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28, state_based=True)
clean = ak.ChatterFilter().fit_transform(res.log).alarms_only()
train, test = [ak.mlops.time_split](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.time_split.html#alarmkit.mlops.time_split)(clean, 0.5)

```

## Learning and testing the rules

The miner looks for chains within five minutes. A rule needs a transition confidence of 0.8 and at least five supporting cases in the training weeks.

```Python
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
[plot_suppression](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_suppression.html#alarmkit.viz.plot_suppression)(rep.head(15))
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 03 suppression rules](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_03_suppression_rules_001.png)

```
19 rules; examples:
                      antecedent relation consequent  transition_confidence  count
              R.L.HI -B-> R.L.HI        B    SP.L.HI                  0.872     95
  R.L.HI -B-> R.L.HI -B-> R.L.HI        B    SP.L.HI                  0.908     89
R.L.HI -B-> SP.L.HI -B-> SP.L.HI        B   CO.BL.HI                  0.977     86
 R.L.HI -B-> R.L.HI -B-> SP.L.HI        B   CO.BL.HI                  0.895     85
             R.L.HI -B-> SP.L.HI        B   CO.BL.HI                  0.872     82
R.L.HI -B-> SP.L.HI -B-> SP.L.HI        B    FT.L.LO                  0.864     76
          total  suppressed  ratio  n_rules
alarm
CO.BL.HI    112          64  0.571       11
SP.L.HI     146          59  0.404        4
FT.L.LO     100          32  0.320        2
K.I.HI     3335         315  0.094        1
CO.BT.LO    430           9  0.021        1
suppressible share of the test annunciations: 0.062

```

Nineteen rules pass. The most frequent ones describe one physical event, the level wave after a feed disturbance: reactor level, then separator level, then column bottom level. After two reactor level alarms in a row the separator alarm follows with confidence 0.87. Once the separator alarm has come as well, the column alarm follows with 0.98: the further the wave has travelled, the more certain its next step.

On the test weeks the rules mark **6 %** of all annunciations. The figure shows how unevenly this is distributed: 57 % of the column bottom level alarms and 40 % of the separator level alarms are predictable, but under 10 % of the compressor current alarms. Suppression by rules removes the echo of a few well-understood disturbances; it does not cure a bad actor.

## How long to wait for the predicted alarm

A rule needs a time-out. `transition_times` collects the delays between the antecedent and the consequent.

```Python
d = [ak.patterns.transition_times](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.transition_times.html#alarmkit.patterns.transition_times)(train, "R.L.HI", "SP.L.HI", window="30min")
print(len(d), "transitions; followed:", round(d.attrs["followed"], 2),
      "; median", d.median(), "s; 95 %:", d.quantile(0.95), "s")
print("lognormal fit: mu =", round(d.attrs["mu"], 2), "sigma =", round(d.attrs["sigma"], 2))
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6, 2.8))
ax.hist(d / 60, bins=30, color="#285780")
ax.axvline(d.quantile(0.95) / 60, color="#D55E00", ls="--", lw=1)
ax.set_xlabel("minutes from the reactor level alarm to the separator level alarm")
ax.set_ylabel("transitions")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 03 suppression rules](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_03_suppression_rules_002.png)

```
122 transitions; followed: 0.99 ; median 122.5 s; 95 %: 641.4999999999992 s
lognormal fit: mu = 4.71 sigma = 1.22

```

Half of the separator alarms come within two minutes of the reactor alarm, 95 % within eleven (dashed line), and the tail is long: propagation times are close to lognormal. The 95th percentile is a sensible time-out for the rule. An alarm arriving later is no longer “the predicted one” and is shown.

## Take-away

- Judge rules on a **later period**, never on the data they were mined from.

- `apply` only *marks* annunciations. Each rule has to be reviewed (`rules.approve`), documented and tested before it changes what the operator sees; ISA-18.2 calls this designed suppression.

- Put priority-1 and safety-credited alarms on the `exclude` list.

**Total running time of the script:** (0 minutes 1.117 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
