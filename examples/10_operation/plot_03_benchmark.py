"""
How good is a method, and how sure are we? A benchmark and model cards
======================================================================

A number from one run on one data set says little. Run the same analysis on
another month of the same plant and the number changes. How much?

``mlops.benchmark`` runs a fixed set of tasks on a labelled log, always with
the first half for training and the second half for testing:

* alarm load (KPIs),
* nuisance reduction by the filters,
* suppression rules,
* next-alarm prediction,
* flood classification and fault isolation.

Running it on three simulated months that differ only in their random seed
gives a mean and a standard deviation for every result.

The second part shows a *model card*: a short record that states what a model
is for, what data it was trained on, how well it works and where it must not
be trusted.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 11,
   *Bringing alarm analytics into operation*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 11.3, `Model cards and versioning <https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#sec-11-3>`__
   * Section 11.7, `A common benchmark <https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#sec-11-7>`__
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.viz import PALETTE

# %%
# Three plant histories
# ---------------------

# [snippet:bench]
runs = []
for seed in (0, 1, 2):
    b = ak.mlops.benchmark(ak.datasets.load_plant(days=28, random_state=seed, state_based=True))
    runs.append(b.assign(seed=seed))
table = pd.concat(runs).groupby(["task", "method", "metric"])["value"].agg(["mean", "std"]).round(3)
print(table.to_string())
# [/snippet:bench]

# %%
# Read the ``std`` column next to every ``mean``.
#
# * **Method results are stable.** Fault isolation is 0.90 ± 0.04, the
#   next-alarm top-3 accuracy 0.49 ± 0.02, the reduction by the chatter
#   filter 0.39 ± 0.03.
# * **Load KPIs are not.** The share of time in flood is 19 % ± 17 %: it
#   depends on how the faults of a month happen to fall. One month is not
#   enough to characterise the load of a plant.
# * **The number of suppression rules** varies widely (210 ± 163), but the
#   share of alarms they predict much less (0.09 ± 0.03). The same
#   regularities are described by a varying number of overlapping rules.
#
# A model card
# ------------

# [snippet:card]
card = ak.ModelCard(name="suppression-rules-plant", task="alarm suppression",
                    data={"source": "PlantSimulator, 28 days, seed 0", "split": "time, 50/50"},
                    metrics={"suppressed_share": round(float(runs[0].query("metric == 'suppressed_share'")["value"].iloc[0]), 3)},
                    intended_use="decision support; rules are applied only after review by the safety engineer",
                    limitations="rules learned in one operating envelope; re-validate after any change of limits")
print(card.to_markdown()[:400])
# [/snippet:card]
sel = table.reset_index()
sel = sel[sel["metric"].isin(["top1", "top3", "accuracy", "suppressed_share", "reduction"])]
fig, ax = plt.subplots(figsize=(8, 3.6))
labels = sel["task"] + "\n" + sel["method"] + " " + sel["metric"]
ax.barh(range(len(sel)), sel["mean"], xerr=sel["std"], color=PALETTE[0])
ax.set_yticks(range(len(sel)), labels, fontsize=7)
ax.invert_yaxis()
ax.set_xlim(0, 1)
plt.tight_layout()
plt.show()

# %%
# The card is plain text and travels with the model. Two of its lines cannot
# be checked by any program: *intended use* ("rules are applied only after
# review by the safety engineer") and *limitations* ("re-validate after any
# change of limits"). They are the reason the card exists.
#
# The figure summarises the benchmark; the error bars are the standard
# deviations over the three runs.
#
# Take-away
# ---------
#
# * Report results with their spread over several periods or seeds.
# * Compare methods on the same split of the same data; ``benchmark`` makes
#   this one line.
# * Write the card when the model is trained, not when the auditor asks.
