"""
From the log to a saved model: pipelines, honest validation, hand-over
======================================================================

The classes of alarmkit follow the scikit-learn conventions. This is a
practical matter: it means the feature extraction and the model can be put
into one ``Pipeline``, tuned together with ``GridSearchCV``, validated with a
suitable splitter and saved as one object.

The example goes through the routine of putting a model into service:

1. a look at the week (KPI dashboard),
2. tuning a flood classifier, validated only on floods *later* than the
   training floods,
3. saving the model with its model card,
4. the facts of one shift for the hand-over.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 11,
   *Bringing alarm analytics into operation*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 11.2, `Validation that respects time <https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#sec-11-2>`__
   * Section 11.3, `Model cards and versioning <https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#sec-11-3>`__
   * Section 11.4, `Watching the alarm system for change <https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#sec-11-4>`__
"""

import tempfile

import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline

import alarmkit as ak
from alarmkit.viz import plot_kpi_dashboard

# %%
# The week at a glance
# --------------------

res = ak.datasets.load_plant(days=56, state_based=True)
log = ak.ChatterFilter().fit_transform(res.log)
plot_kpi_dashboard(log.filter(start="2025-03-10", end="2025-03-17"), by="console")
plt.show()

# %%
# The dashboard has three panels: the alarm rate per console over the week,
# the ten most frequent alarms, and the position of the week on the EEMUA
# chart (average against peak rate).
#
# Tuning a pipeline with forward-chaining validation
# --------------------------------------------------
#
# The pipeline is a bag-of-alarms vectoriser followed by a logistic
# regression. Two things are tuned: how many of the first alarms of a flood
# are used (``first_k``) and the regularisation (``C``).
#
# ``EpisodeSplit(n_splits=4)`` divides the time-ordered floods into five
# blocks and trains on blocks 1, 1–2, 1–3, 1–4, testing each time on the block
# that follows. A random split would let the model train on floods that
# happened *after* the ones it is tested on, and the accuracy would look
# better than it will be in use.

eps = ak.flood_episodes(log.alarms_only(), label="fault_id", unique=True)
eps = eps.filter(mask=[e.label != 0 for e in eps])
# [snippet:pipeline]
pipe = Pipeline([("bag", ak.BagOfAlarms(binary=True)), ("clf", LogisticRegression(max_iter=2000))])
grid = GridSearchCV(pipe, {"bag__first_k": [2, 4, 8, None], "clf__C": [0.1, 1.0, 10.0]},
                    cv=ak.mlops.EpisodeSplit(n_splits=4))
grid.fit(eps.sequences, [str(v) for v in eps.labels])
print("best parameters:", grid.best_params_, " accuracy on later floods:", round(grid.best_score_, 3))
# [/snippet:pipeline]

# %%
# The best pipeline uses the whole flood (``first_k=None``) with weak
# regularisation and reaches 87.5 % on later floods. This is the number to
# quote: it is what the model achieves on floods it could not have seen.
#
# Saving the model with its card
# ------------------------------

# [snippet:save]
card = ak.ModelCard(name="flood-classifier", task="fault isolation from alarm floods",
                    data={"source": "PlantSimulator, 56 days", "validation": "forward chaining, 4 folds"},
                    metrics={"accuracy": round(float(grid.best_score_), 3)},
                    intended_use="suggestion to the operator; not an input of automatic actions")
with tempfile.TemporaryDirectory() as folder:
    ak.mlops.save_model(grid.best_estimator_, folder, card)
    model, loaded = ak.mlops.load_model(folder)
print(loaded.name, "->", model.predict([eps[0].states])[0], "(true:", eps[0].label, ")")
# [/snippet:save]

# %%
# The model is written to a folder together with its card (JSON and Markdown)
# and read back. A stored model is a pickle; load it only from a location you
# trust.
#
# The facts of a shift
# --------------------
#
# ``handover_summary`` collects what the next crew should know about a shift.
# ``response_times`` measures how the operators dealt with the alarms.

# [snippet:handover]
shift = ak.operator.handover_summary(log, start="2025-03-12 06:00", end="2025-03-12 14:00")
print({k: v for k, v in shift.items() if not isinstance(v, (list, dict))})
rt = ak.operator.response_times(log)
print("median acknowledgement time:", rt["ack_s"].median(), "s; cleared before acknowledged:",
      round(rt["rtn_before_ack"].mean(), 3))
# [/snippet:handover]

# %%
# The morning shift of 12 March had 77 alarms and one flood. Over the whole
# log the median time to acknowledge an alarm is 77 seconds, and **73 % of the
# alarms clear before they are acknowledged**. An alarm that goes away without
# anyone doing anything did not need an operator. This one number says more
# about the quality of an alarm system than most charts.
#
# Take-away
# ---------
#
# * Build pipelines, so that the feature extraction is tuned and saved with
#   the model.
# * Validate forward in time, always.
# * Save the card with the model.
# * Track the share of alarms that clear before acknowledgement.
