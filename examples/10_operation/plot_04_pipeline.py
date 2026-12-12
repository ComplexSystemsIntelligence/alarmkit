"""
A scikit-learn pipeline, from the log to a saved model
======================================================

Every transformer and model of alarmkit follows the scikit-learn conventions,
so feature extraction and classification are tuned together, validated on
later episodes only, and stored with a model card.
"""

import tempfile

import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline

import alarmkit as ak
from alarmkit.viz import plot_kpi_dashboard

res = ak.datasets.load_plant(days=56, state_based=True)
log = ak.ChatterFilter().fit_transform(res.log)
plot_kpi_dashboard(log.filter(start="2025-03-10", end="2025-03-17"), by="console")
plt.show()

# %%
# Tuning a pipeline with forward-chaining validation
# --------------------------------------------------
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
# The facts of a shift
# --------------------
# [snippet:handover]
shift = ak.operator.handover_summary(log, start="2025-03-12 06:00", end="2025-03-12 14:00")
print({k: v for k, v in shift.items() if not isinstance(v, (list, dict))})
rt = ak.operator.response_times(log)
print("median acknowledgement time:", rt["ack_s"].median(), "s; cleared before acknowledged:",
      round(rt["rtn_before_ack"].mean(), 3))
# [/snippet:handover]
