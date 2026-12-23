> Each of the earlier examples answered one question. In a control room the questions come together, at every new alarm: was this alarm predictable from the ones before it? (suppression rules)

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_02_online_assistant.html

# All models together: an online assistant and its explanations

Each of the earlier examples answered one question. In a control room the questions come together, at every new alarm:

- was this alarm predictable from the ones before it? (suppression rules)

- is a flood under way, and which past flood does it resemble? (flood classifier)

- which alarms are likely to follow? (next-alarm predictor)

- what did operators do in such situations? (action recommender)

`OnlineAssistant` runs the four models on a stream of alarms in time order and annotates every alarm with the answers available *at that moment*. Replaying a past period shows what the operator would have seen.

The second half of the example turns the annotations into a short text. A language model can write such a text fluently, and can invent an alarm or a cause just as fluently. So the evidence is first collected in a record in which every item has an identifier, and the text may use only these items and must cite them.

In the book

The method, its parameters and the reading of the results are explained in Chapter 11, *Bringing alarm analytics into operation*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 11.5, [An online assistant beside the operator](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#sec-11-5)

- Section 11.6, [Explaining the situation in words](https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html#sec-11-6)

```Python
import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import [PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE), [plot_timeline](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_timeline.html#alarmkit.viz.plot_timeline)

res = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28, state_based=True)
log = ak.ChatterFilter().fit_transform(res.log)
train, test = [ak.mlops.time_split](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.time_split.html#alarmkit.mlops.time_split)(log, 0.5)

```

## Training the models and replaying two weeks

The four models are trained on the first two weeks. The assistant then replays the last two.

```Python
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

```

```
7693 alarms replayed; 1440 predicted by rules; 3513 during floods
               time    alarm                         flood_class                                                     next recommended_action
2025-03-17 06:12:05 CO.TT.LO Separator liquid valve stuck closed   [(CO.P.LO, 0.376), (CO.BT.LO, 0.219), (K.I.HI, 0.137)]       OP.DC_MANUAL
2025-03-17 06:13:05 CO.BL.LL Separator liquid valve stuck closed [(CO.TT.LO, 0.696), (CO.P.LO, 0.062), (CO.BT.HI, 0.036)]       OP.DC_MANUAL
2025-03-17 06:13:15  CO.P.LO Separator liquid valve stuck closed   [(K.I.HI, 0.379), (CO.BL.LL, 0.31), (CO.TT.LO, 0.086)]       OP.DC_MANUAL
2025-03-17 06:13:35 CO.BL.LL Separator liquid valve stuck closed   [(CO.TT.LO, 0.396), (R.P.LO, 0.333), (CO.P.LO, 0.062)]       OP.DC_MANUAL
2025-03-17 06:13:40 CO.TT.LO Separator liquid valve stuck closed   [(CO.P.LO, 0.638), (CO.BT.LO, 0.107), (K.I.HI, 0.062)]       OP.DC_MANUAL

```

Of 7693 alarms, 1440 (19 %) were predicted by a rule and 3513 (46 %) were annunciated during floods.

The table shows the first alarms of one flood with their annotations. Three things can be read from it.

- `flood_class`: from the first rows on, the flood is recognised as a *stuck separator liquid valve*. That is the fault that caused it.

- `next`: the expected next alarms are column alarms (low top temperature, low pressure). When the separator valve sticks, the column loses its feed. The predictions make physical sense.

- `recommended_action`: `OP.DC_MANUAL`, the manual operation of the decanter valve. **This is the wrong action**; it is the response to a different fault that raises similar column alarms.

The last point is the most instructive. The classifier, which compares whole floods, is right. The recommender, which looks only at the alarms of the last minutes, is misled by the column alarms. Two models can disagree, and the assistant shows both.

## Evidence and explanation

`situation_context` collects the evidence at one moment of the flood; `OperatorAssistant().explain` writes it out with a fixed template.

```Python
t = alarms[alarms["in_flood"]]["time"].iloc[10]
ctx = [ak.llm.situation_context](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.situation_context.html#alarmkit.llm.situation_context)(test, now=t, mad=res.mad, flood_classifier=fc, flood_library=floods,
                               predictor=predictor, recommender=recommender)
print([ak.llm.OperatorAssistant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.OperatorAssistant.html#alarmkit.llm.OperatorAssistant)().explain(ctx))          # template text; pass llm=... for a language model
prompt = [ak.llm.build_prompt](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.llm.build_prompt.html#alarmkit.llm.build_prompt)(ctx, task="explain")
print(prompt[:420], "...")
ax = [plot_timeline](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_timeline.html#alarmkit.viz.plot_timeline)(test, start=t - ak.to_timedelta("15min"), end=t + ak.to_timedelta("5min"), color_by="punit")
ax.axvline(15, color=[PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)[1], ls="--")
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 02 online assistant](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_02_online_assistant_001.png)

```
6 alarms in the last 10 minutes. Active: SP.L.HH [A6], SP.L.HI [A2], CO.BT.LO [A9]. SP.L.HH: Open LV-401 manually, check column feed [A6]. SP.L.HI: Open LV-401 manually, check column feed [A2]. CO.BT.LO: Check column bottom temperature [A9]. The flood resembles past floods of class Separator liquid valve stuck closed [F1]. Next alarm expected: CO.TT.LO (p=0.20) [P1]. In similar situations operators did OP.REBOILER_SWITCH (5 cases) [R1].
You support the operators of an industrial plant. Explain the current alarm situation to the control-room operator in at most 120 words: what is probably happening, which alarms matter most, and what the documented corrective actions are.

Rules:
- Use only the evidence below; do not invent alarms, values, causes or actions.
- Cite the id of every item you use in square brackets, e.g. [A2], [F1], [R1].
- If the evide ...

```

The printed explanation is built from identified items: `[A6]`, `[A2]` and `[A9]` are active alarms with the corrective action documented for them in the master alarm database, `[F1]` is the flood class, `[P1]` the predicted next alarm, `[R1]` the recommended action with its number of past cases. For the separator level alarms the documented action is to open LV-401 manually. That is the right response, and it comes from the alarm documentation, not from a model.

Below it, the beginning of the prompt that would be sent to a language model: use only the evidence, cite the identifier of every item. With these rules an answer can be checked mechanically: a sentence without an identifier, or with an identifier that is not in the record, is not supported. To use a language model, pass a function as `llm=`; the package provides `ak.llm.anthropic_llm`, which reads the API key from the environment.

The figure shows the twenty minutes around the explained moment (dashed line), one row per alarm, coloured by production unit.

## Take-away

- Replay before deployment; it shows what the operator would have been shown.

- The documented response of the alarm is the most reliable guidance and comes first. Model output is supplementary.

- Any generated text for operators should cite its evidence and remain a suggestion.

**Total running time of the script:** (0 minutes 7.643 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
