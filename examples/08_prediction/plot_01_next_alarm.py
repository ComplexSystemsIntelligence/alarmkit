"""
What comes next? Predicting the next event of a sequence
========================================================

The simplest way to predict the next alarm is to look up what followed the
same alarms in the past. Two predictors built on this idea are compared.

* The **Markov model** counts. Order 1 asks "what followed the last
  event?", order 3 "what followed the last three events?". A long context
  is specific but rarely seen, so the model mixes the answers of all orders
  and falls back on the shorter contexts when the longer one is unknown.
* The **progression predictor** searches. It aligns the events seen so far
  with a library of past episodes and reports how the most similar ones
  continued, several steps ahead.

Both are tested on the alkylation log (alarms ``A...`` and operator actions
``O...``). The first 70 % of the traces are the past, the last 30 % the
future. Accuracy is given as *top-k*: is the true next event among the k most
probable predictions? An operator can read a list of three.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 9,
   *Predicting alarms*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 9.2, `The next alarm of a sequence <https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#sec-9-2>`__
"""

import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.prediction import next_event_dataset, top_k_accuracy
from alarmkit.viz import PALETTE

alk = ak.datasets.load_alkylation()
traces = alk.episodes(by="trace", min_events=2)
n = int(0.7 * len(traces))
train, test = traces[:n], traces[n:]

# %%
# Three models, one test
# ----------------------
#
# ``next_event_dataset`` turns every trace into (events so far, next event)
# pairs. ``dedupe=True`` removes immediate repetitions, so the models are not
# rewarded for predicting that a repeating alarm repeats.

# [snippet:predict]
Xte, yte = next_event_dataset(test, max_prefix=10, dedupe=True)
Xtr, ytr = next_event_dataset(train, max_prefix=10, dedupe=True)
rows = []
for name, model in (("Markov order 1", ak.NextAlarmPredictor(max_order=1, dedupe=True)),
                    ("Markov order 3", ak.NextAlarmPredictor(max_order=3, dedupe=True)),
                    ("Progression", ak.ProgressionPredictor())):
    model.fit(train) if name == "Progression" else model.fit(Xtr, ytr)
    P = model.predict_proba(Xte)
    acc = {f"top{k}": top_k_accuracy(model, Xte, yte, k, proba=P) for k in (1, 3, 5)}
    rows.append({"model": name, **acc})
print(pd.DataFrame(rows).round(3).to_string(index=False))
# [/snippet:predict]

# %%
# How to read these numbers:
#
# * **31 % exact, 50 % in the top three, 60 % in the top five.** The log has
#   hundreds of different events, so a blind guess would be right in well
#   under 1 % of the cases. The short list is useful; the single guess is not
#   reliable.
# * **Order 3 is not better than order 1.** The traces are short, and a
#   context of three events has usually been seen too rarely to be trusted.
#   More memory helps only when there are data to fill it.
# * **The progression predictor scores lower** (24 %). It is not built to win
#   this test: it returns whole continuations taken from real episodes.
#
# A predicted progression
# -----------------------
#
# The first two events of a test trace are shown to the progression predictor,
# and it returns the expected events of the following steps.

# [snippet:progression]
pp = ak.ProgressionPredictor(horizon=4).fit(train)
prefix = test[5].states[:3]
print("observed:", prefix)
cont = pp.continuation(prefix)                  # alarms expected in the next steps
print(cont.groupby("step").head(2).round(2).to_string(index=False))
# [/snippet:progression]
d = pd.DataFrame(rows).set_index("model")
ax = d.plot.bar(color=PALETTE[:3], figsize=(6, 3.2), rot=0)
ax.set_ylabel("accuracy")
ax.set_ylim(0, 1)
plt.tight_layout()
plt.show()

# %%
# After the alarm pair A309, A330 the library says: most often A309 returns
# (43 % of the matching episodes), otherwise A183 follows; and one step later
# A183 in every matching episode. This is the kind of answer an operator can
# check: "in the past, episodes that began like this continued so".
#
# Take-away
# ---------
#
# * Start with a Markov model of order 1 or 2. It is the baseline every other
#   predictor has to beat, and on short traces it is hard to beat.
# * Report top-3 or top-5 accuracy and show a short list.
# * For what happens beyond the next step, see :ref:`event trees
#   <sphx_glr_auto_examples_08_prediction_plot_05_event_tree.py>`.
