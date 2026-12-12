"""
An online operator assistant
============================

The models of the previous chapters are combined into one stream processor:
for every incoming alarm it reports whether a suppression rule predicted it,
whether a flood is under way and what past floods it resembles, the expected
next alarms and the action that operators took in similar situations. The
same evidence feeds an explanation for the operator — a template text here,
or a language model when one is provided.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import PALETTE, plot_timeline

res = ak.datasets.load_plant(days=28, state_based=True)
log = ak.ChatterFilter().fit_transform(res.log)
train, test = ak.mlops.time_split(log, 0.5)

# [snippet:assistant]
miner = ak.MultiTemporalMiner(window="5min", min_support=0.02, min_confidence=0.0, max_length=3, max_duration=3600)
rules = ak.SuppressionRules(min_confidence=0.8, min_count=5, miner=miner).fit(train.alarms_only())
traces = train.alarms_only().segment("60s", min_events=2)
predictor = ak.NextAlarmPredictor(max_order=2, dedupe=True).fit(traces)
floods = ak.flood_episodes(train, label="fault", unique=True)
fc = ak.FloodClassifier(method="jaccard", n_neighbors=1).fit(floods, floods.labels)
recommender = ak.ActionRecommender(window="15min").fit(train)
assistant = ak.OnlineAssistant(rules=rules, predictor=predictor, flood_classifier=fc, recommender=recommender)
notes = assistant.run(test)
alarms = notes[notes["kind"] == "alarm"]
print(len(alarms), "alarms replayed;", int(alarms["suppressible"].sum()), "predicted by rules;",
      int(alarms["in_flood"].sum()), "during floods")
print(alarms[alarms["in_flood"]][["time", "alarm", "flood_class", "next", "recommended_action"]].head(5)
      .to_string(index=False))
# [/snippet:assistant]

# %%
# Evidence and explanation
# ------------------------
# [snippet:explain]
t = alarms[alarms["in_flood"]]["time"].iloc[10]
ctx = ak.llm.situation_context(test, now=t, mad=res.mad, flood_classifier=fc, flood_library=floods,
                               predictor=predictor, recommender=recommender)
print(ak.llm.OperatorAssistant().explain(ctx))          # template text; pass llm=... for a language model
prompt = ak.llm.build_prompt(ctx, task="explain")
print(prompt[:420], "...")
# [/snippet:explain]
ax = plot_timeline(test, start=t - ak.to_timedelta("15min"), end=t + ak.to_timedelta("5min"), color_by="punit")
ax.axvline(15, color=PALETTE[1], ls="--")
plt.tight_layout()
plt.show()
