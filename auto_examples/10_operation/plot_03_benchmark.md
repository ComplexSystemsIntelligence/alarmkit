> A number from one run on one data set says little. Run the same analysis on another month of the same plant and the number changes.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_03_benchmark.html

# How good is a method, and how sure are we? A benchmark and model cards

A number from one run on one data set says little. Run the same analysis on another month of the same plant and the number changes. How much?

`mlops.benchmark` runs a fixed set of tasks on a labelled log, always with the first half for training and the second half for testing:

- alarm load (KPIs),

- nuisance reduction by the filters,

- suppression rules,

- next-alarm prediction,

- flood classification and fault isolation.

Running it on three simulated months that differ only in their random seed gives a mean and a standard deviation for every result.

The second part shows a *model card*: a short record that states what a model is for, what data it was trained on, how well it works and where it must not be trusted.

In the book

The method, its parameters and the reading of the results are explained in Chapter 11, *Bringing alarm analytics into operation*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 11.3, [Model cards and versioning](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#sec-11-3)

- Section 11.7, [A common benchmark](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#sec-11-7)

```Python
import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.viz import [PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)

```

## Three plant histories

```Python
runs = 
for seed in (0, 1, 2):
    b = [ak.mlops.benchmark](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.benchmark.html#alarmkit.mlops.benchmark)([ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28, random_state=seed, state_based=True))
    runs.append(b.assign(seed=seed))
table = [pd.concat](https://pandas.pydata.org/docs/reference/api/pandas.concat.html#pandas.concat)(runs).groupby(["task", "method", "metric"])["value"].agg(["mean", "std"]).round(3)
print(table.to_string())

```

```
                                                                  mean      std
task                 method                 metric
fault isolation      bag+RF (first 5)       accuracy             0.899    0.037
flood classification Smith-Waterman 1-NN    accuracy             0.745    0.011
load                 kpi                    avg_per_10min        1.936    0.308
                                            pct_time_in_flood   19.303   16.813
                                            peak_per_10min      23.000    2.646
                                            top10_share         68.575    2.499
next alarm           Markov                 top1                 0.253    0.014
                                            top3                 0.487    0.016
                     Progression            top1                 0.243    0.006
                                            top3                 0.470    0.023
nuisance             Chatter+DurationFilter reduction            0.623    0.093
                     ChatterFilter          reduction            0.390    0.026
suppression          SuppressionRules       n_rules            209.667  162.805
                                            suppressed_share     0.088    0.034

```

Read the `std` column next to every `mean`.

- **Method results are stable.** Fault isolation is 0.90 ± 0.04, the next-alarm top-3 accuracy 0.49 ± 0.02, the reduction by the chatter filter 0.39 ± 0.03.

- **Load KPIs are not.** The share of time in flood is 19 % ± 17 %: it depends on how the faults of a month happen to fall. One month is not enough to characterise the load of a plant.

- **The number of suppression rules** varies widely (210 ± 163), but the share of alarms they predict much less (0.09 ± 0.03). The same regularities are described by a varying number of overlapping rules.

## A model card

```Python
card = ak.ModelCard(name="suppression-rules-plant", task="alarm suppression",
                    data={"source": "PlantSimulator, 28 days, seed 0", "split": "time, 50/50"},
                    metrics={"suppressed_share": round(float(runs[0].query("metric == 'suppressed_share'")["value"].iloc[0]), 3)},
                    intended_use="decision support; rules are applied only after review by the safety engineer",
                    limitations="rules learned in one operating envelope; re-validate after any change of limits")
print(card.to_markdown()[:400])
sel = table.reset_index()
sel = sel[sel["metric"].isin(["top1", "top3", "accuracy", "suppressed_share", "reduction"])]
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(8, 3.6))
labels = sel["task"] + "\n" + sel["method"] + " " + sel["metric"]
ax.barh(range(len(sel)), sel["mean"], xerr=sel["std"], color=[PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)[0])
ax.set_yticks(range(len(sel)), labels, fontsize=7)
ax.invert_yaxis()
ax.set_xlim(0, 1)
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 03 benchmark](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_03_benchmark_001.png)

```
# Model card: suppression-rules-plant

*Task:* alarm suppression
*Version:* 1.0
*Created:* 2026-12-23T12:10:47+00:00 (alarmkit 1.0.2)

## Data

- **source**: PlantSimulator, 28 days, seed 0
- **split**: time, 50/50

## Parameters

## Metrics

- **suppressed_share**: 0.08

## Intended use

decision support; rules are applied only after review by the safety engineer

## Limitations

rules learn

```

The card is plain text and travels with the model. Two of its lines cannot be checked by any program: *intended use* (“rules are applied only after review by the safety engineer”) and *limitations* (“re-validate after any change of limits”). They are the reason the card exists.

The figure summarises the benchmark; the error bars are the standard deviations over the three runs.

## Take-away

- Report results with their spread over several periods or seeds.

- Compare methods on the same split of the same data; `benchmark` makes this one line.

- Write the card when the model is trained, not when the auditor asks.

**Total running time of the script:** (1 minutes 0.853 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
