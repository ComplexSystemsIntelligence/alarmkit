# 11 Bringing alarm analytics into operation

> A model that worked in a notebook has not yet helped anyone. This chapter covers what happens after the analysis: validating models without leaking the future into the past, documenting them in model cards, watching the alarm…

Source: https://complexsystemsintelligence.github.io/alarmkit/book/11-bringing-alarm-analytics-into-operation.html

## Chapter 11
Bringing alarm analytics into operation

A model that worked in a notebook has not yet helped anyone. This chapter covers what happens after the analysis: validating models without leaking the future into the past, documenting them in model cards, watching the alarm system for lasting changes, running the models together as an online assistant beside the operator, explaining the situation in words with a language model that may only use the evidence, and comparing methods on a common benchmark.

| Lifecycle stage | Monitoring and assessment (H); management of change (I); audit (J); operation (F) with decision support |
|---|---|
| The standards ask | Performance is measured continuously against targets; every change to the alarm system is assessed, authorised, documented and tested; the practice is audited against the alarm philosophy |
| Question | Does the model work on data it has not seen, who approved it and for what, has the alarm system changed since, and how do the models reach the operator without becoming a hazard of their own? |
| Input | Time-ordered logs and episodes; trained models; daily indicators; the master alarm database |
| Result | Honest estimates of performance; model cards stored with the models; drift reports; an annotated alarm stream and explanations that cite their evidence; comparable benchmark results |

### 11.1 Models are changes to the alarm system

The lifecycle of section [1.2](https://complexsystemsintelligence.github.io/alarmkit/book/01-alarm-management-as-a-data.html#what-the-standards-require) has three stages that surround all the others: monitoring and assessment, management of change, and audit. They exist because an alarm system degrades without anyone deciding that it should, through limits adjusted during one night shift, alarms added after one incident and never removed, and instruments that age. The standards answer with discipline: measure continuously, let no change in without assessment and documentation, and check from time to time that practice matches the philosophy.

Data-driven models enter this discipline in two roles. They are instruments of monitoring, and the drift monitor of this chapter is one. And they are changes themselves. A suppression rule, a predictive alarm or a suggested action alters what the operator sees or does, exactly as a new alarm limit would, and it should pass the same gate: a stated purpose, evidence that it works on data it has not seen, a named person who approved it, a record of its limits, and a watch on its performance afterwards. The sections of this chapter supply the pieces in this order.

### 11.2 Validation that respects time

Alarm data are time series of events, and the usual random cross-validation leaks information: a model trained on a random half of the floods has seen the neighbours in time of every test flood, often the same fault in the same operating mode an hour earlier. Every result in this book is therefore computed on a later period than the one the model was trained on. time_split cuts a log at a fraction of its time span, and EpisodeSplit is a scikit-learn cross-validator for time-ordered episodes: the episodes are divided into n+1 consecutive blocks, and fold i trains on the first i blocks and tests on the next one, with an optional gap between them. With 100 episodes and four folds the models are trained on episodes 1–20, 1–40, 1–60 and 1–80 and tested on the twenty that follow. The estimate is the average over models trained on growing histories, as they would be in a plant, and the early folds show how much history the method needs. Because every estimator of the package follows the scikit-learn conventions, it works with cross_val_score, GridSearchCV and pipelines without adaptation [[18]].

The feature extractors are scikit-learn transformers too: BagOfAlarms, SequenceVectorizer, FirstAlarmsEncoder and EpisodeFeatures turn episodes into feature matrices. Two more transformers, RollingFeatures and MaxMinWindowFeatures, do the same for process data. Feature extraction and model are therefore tuned together in one pipeline.

```
pipe = Pipeline([("bag", ak.BagOfAlarms(binary=True)), ("clf", LogisticRegression(max_iter=2000))])
grid = GridSearchCV(pipe, {"bag__first_k": [2, 4, 8, None], "clf__C": [0.1, 1.0, 10.0]},
                    cv=ak.mlops.EpisodeSplit(n_splits=4))
grid.fit(eps.sequences, [str(v) for v in eps.labels])
print("best parameters:", grid.best_params_, " accuracy on later floods:", round(grid.best_score_, 3))

```

Example 10_operation/plot_04_pipeline:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_04_pipeline.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/10_operation/plot_04_pipeline.ipynb)

A grid search over the number of first alarms and the regularisation of a logistic regression, validated on four forward-chaining folds of the floods of eight weeks, selects the model that sees the whole flood and reaches 87.5 percent accuracy on floods later than its training data.

The second rule is to keep the reference simple. A next-alarm predictor should be compared with the frequency of the alarms, a fault classifier with a classifier on the bag of the first alarms, a predictive alarm with the alarm limit itself. Several results of the previous chapters, the random forest that matched the recurrent network among them, show that the simple reference is often hard to beat.

### 11.3 Model cards and versioning

A model that changes what the operator sees is part of the alarm system and needs the same management of change as a new alarm limit. ModelCard records what the model is for, the data it was trained on, its parameters and metrics, its intended use and its limitations; save_model writes the model together with the card in JSON and Markdown, so that the card travels with the model into the documentation of the alarm system.

```
card = ak.ModelCard(name="suppression-rules-plant", task="alarm suppression",
                    data={"source": "PlantSimulator, 28 days, seed 0", "split": "time, 50/50"},
                    metrics={"suppressed_share": round(float(runs[0].query("metric == ’suppressed_share’")["value"].iloc[0]), 3)},
                    intended_use="decision support; rules are applied only after review by the safety engineer",
                    limitations="rules learned in one operating envelope; re-validate after any change of limits")
print(card.to_markdown()[:400])

```

Example 10_operation/plot_03_benchmark:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_03_benchmark.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/10_operation/plot_03_benchmark.ipynb)

ModelCard(name, task, version="1.0", data={}, parameters={}, metrics={}, intended_use="", limitations="", approved_by="")

data: source, period and split. metrics: the results on the test period. intended_use, limitations: what the model may be used for and where it must not be trusted. approved_by: the person who authorised it. The date of creation and the version of the package are recorded automatically. to_markdown() and to_json() export the card; save_model(model, folder, card) and load_model(folder) keep model and card together.

load_model returns the model with its card. The stored model is a pickle and, like every pickle, must only be loaded from a trusted location.

```
card = ak.ModelCard(name="flood-classifier", task="fault isolation from alarm floods",
                    data={"source": "PlantSimulator, 56 days", "validation": "forward chaining, 4 folds"},
                    metrics={"accuracy": round(float(grid.best_score_), 3)},
                    intended_use="suggestion to the operator; not an input of automatic actions")
with tempfile.TemporaryDirectory() as folder:
    ak.mlops.save_model(grid.best_estimator_, folder, card)
    model, loaded = ak.mlops.load_model(folder)
print(loaded.name, "->", model.predict([eps[0].states])[0], "(true:", eps[0].label, ")")

```

Example 10_operation/plot_04_pipeline:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_04_pipeline.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/10_operation/plot_04_pipeline.ipynb)

The card of the suppression rules states that they are meant for decision support and are applied only after review by the safety engineer, and that they must be validated again after any change of the alarm limits. Neither sentence can be checked by software, which is exactly why they belong in the card.

### 11.4 Watching the alarm system for change

An alarm system that was rationalised once does not stay rationalised. Instruments age, the process is modified, operating modes change, and alarm limits are adjusted one by one; EEMUA 191 therefore asks for continuous monitoring of the performance metrics [[2]]. Monitoring in practice means noticing a lasting change in a noisy daily metric without raising an alarm on every bad day. A fixed limit on the daily value cannot do this: set tight, it reports every bad day; set wide, it misses a moderate change that lasts. The remedy is the one chapter [5](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#designing-informative-alarms) used for noisy process signals, accumulation over time. KPIDriftMonitor applies the Page–Hinkley test to each daily KPI. It learns the mean μ0 and the standard deviation σ0 of a baseline period, standardises every new value, zt=(xt−μ0)∕σ0, and accumulates the part of the deviations that exceeds a tolerated change δ:

| mt=∑i≤t(zi−δ),Mt=mini≤tmi,drift if mt−Mt>λ. | (11.1) |
|---|---|

While the indicator stays at its baseline, the terms zi−δ are mostly negative, mt decreases and the difference from its minimum stays near zero. After a lasting upward shift the terms turn positive and the difference grows by the size of the shift, less δ, every day. Take δ=0.5 and λ=4 and the standardised values 0.2, −0.5, 1.0, 0.3, 2.0, 2.5, 2.2. The sums mt are −0.3, −1.3, −0.8, −1.0, 0.5, 2.5, 4.2, their running minimum settles at −1.3, and the differences are 0, 0, 0.5, 0.3, 1.8, 3.8 and 5.5: the drift is reported on the third day of the shift. A single day at z=3 would have added 2.5 and reported nothing. The two parameters have plain meanings: δ is the change that is not worth reporting, and λ sets the patience, since a shift of size Δ is reported after about λ∕(Δ−δ) days.

KPIDriftMonitor(delta=0.5, threshold=5.0, direction="up")

delta: the tolerated change δ, in baseline standard deviations. threshold: λ; larger values report later and more rarely. direction: "up", "down" or "both"; for alarm loads only increases matter, for the accuracy of a model decreases do. fit(baseline) on a table of daily values; detect(values) returns a flag per indicator and day. After a report the statistic starts again from zero. daily_kpis(log) computes the daily table.

```
good = ak.datasets.load_plant(days=21, random_state=11, fault_interval=6.0, state_based=True).log
bad = ak.datasets.load_plant(days=21, random_state=12, fault_interval=2.0, state_based=True).log
bad = ak.AlarmLog(bad.to_frame().assign(start=lambda d: d["start"] + pd.Timedelta("21D"),
                                        end=lambda d: d["end"] + pd.Timedelta("21D")))
log = ak.ChatterFilter().fit_transform(good.concat(bad))
log = ak.DurationFilter().fit_transform(log)
daily = ak.kpi.daily_kpis(log)[["n_annunciated", "peak_per_10min", "n_unique"]]
baseline = daily.iloc[2:16]                     # two weeks after start-up
mon = ak.KPIDriftMonitor(delta=0.5, threshold=4).fit(baseline)
flags = mon.detect(daily)
print(flags[flags["drift"]].head(5))

```

Example 10_operation/plot_01_drift:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_01_drift.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/10_operation/plot_01_drift.ipynb)

The example joins three weeks of the benchmark plant with three weeks in which faults occur three times as often, after the chattering and fleeting alarms have been filtered. With two weeks of baseline, the monitor reports the first drift in the number of annunciations four days after the change, and confirms it on the following days in the number of annunciations, the peak rate and the number of different alarms (fig. [11.1]). The bad days before the change raise no report, because a single day is not enough to accumulate the statistic.

![Figure 11.1](https://complexsystemsintelligence.github.io/alarmkit/book/figures/10_operation/plot_01_drift_1.png)

Figure 11.1. Daily number of annunciations, peak rate per ten minutes and number of different alarms. The dotted line marks the change of the fault frequency; the dots mark the days on which the Page–Hinkley monitor reports a drift.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/10_operation/plot_01_drift.ipynb)[Example `plot_01_drift.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_01_drift.html)

Between two reviews, the daily picture is the dashboard of plot_kpi_dashboard (fig. [11.2]) and, at the end of every shift, the facts that handover_summary collects for the next crew: the load, the floods, the most frequent and the still standing alarms, and the actions taken. response_times adds how the operators coped.

```
shift = ak.operator.handover_summary(log, start="2025-03-12 06:00", end="2025-03-12 14:00")
print({k: v for k, v in shift.items() if not isinstance(v, (list, dict))})
rt = ak.operator.response_times(log)
print("median acknowledgement time:", rt["ack_s"].median(), "s; cleared before acknowledged:",
      round(rt["rtn_before_ack"].mean(), 3))

```

Example 10_operation/plot_04_pipeline:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_04_pipeline.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/10_operation/plot_04_pipeline.ipynb)

In the benchmark plant the median acknowledgement takes 77 seconds, and 73 percent of the alarms clear before they are acknowledged, the signature of an alarm system in which most alarms need no action.

![Figure 11.2](https://complexsystemsintelligence.github.io/alarmkit/book/figures/10_operation/plot_04_pipeline_1.png)

Figure 11.2. The KPI dashboard of one week: alarm rate per console, the most frequent alarms and the position on the EEMUA chart.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/10_operation/plot_04_pipeline.ipynb)[Example `plot_04_pipeline.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_04_pipeline.html)

The monitor answers the question when to look again; the metrics of chapter [3](https://complexsystemsintelligence.github.io/alarmkit/book/03-measuring-alarm-system-performance.html#measuring-alarmsystem-performance) and the worksheet of section [10.6](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#the-rationalisation-worksheet) answer what to look at. The same monitor watches the models. The daily share of annunciations that the suppression rules predict, the top-3 accuracy of the next-alarm predictor and the share of floods reported as unknown are daily indicators like any other, and a lasting fall of the first two or a rise of the third says that the plant has moved away from the data the models were trained on.

### 11.5 An online assistant beside the operator

The models of the previous chapters each answer one question. OnlineAssistant runs them together on a stream of alarms, in time order, and annotates every annunciation with what the models know at that moment: whether a suppression rule predicted it, whether the plant is in a flood and which known flood it resembles, which alarms are expected next, and which action operators took in similar situations. It keeps a short history of the stream, updates the alarm rate at every event, and asks each model only with what was known at that moment, so a replay of a past period shows exactly what the operator would have been shown. The assistant is trained on the first half of four weeks and replayed on the second.

OnlineAssistant(rules=None, predictor=None, flood_classifier=None, recommender=None, flood_threshold=10, window="10min", history=30)

Every model is optional; the assistant annotates with what it was given. flood_threshold, window: the flood definition of section [8.2](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#detecting-floods). history: the number of recent alarms passed to the predictor and the classifier. run(log) replays a log and returns one row per event with the columns suppressible, in_flood, flood_class, next and recommended_action.

```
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

Example 10_operation/plot_02_online_assistant:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_02_online_assistant.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/10_operation/plot_02_online_assistant.ipynb)

Of the 7693 annunciations of the replayed fortnight, the rules predicted 1440 and 3513 fell into floods. Figure [11.3] shows twenty minutes of one flood with the annotations. The first annotated alarms of the flood are already classified as a stuck separator liquid valve, the fault behind it, and the expected next alarms are those that the column raises when its feed stops. The recommended action, however, is the manual operation of the decanter valve, the response to another fault that raises similar column alarms. The assistant reports what the history says, and the history of a recommender is only as good as the variety of situations it has seen.

![Figure 11.3](https://complexsystemsintelligence.github.io/alarmkit/book/figures/10_operation/plot_02_online_assistant_1.png)

Figure 11.3. Alarms of the replayed test period around a flood caused by the stuck separator liquid valve. The dashed line marks the moment for which the situation is explained below.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/10_operation/plot_02_online_assistant.ipynb)[Example `plot_02_online_assistant.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_02_online_assistant.html)

### 11.6 Explaining the situation in words

The annotations of the assistant are tables, and in a flood the operator has no time to read tables. Large language models can turn the evidence into a few sentences, but they also invent alarms, causes and actions with the same fluency. The llm module therefore separates the two steps. situation_context collects the evidence at a given moment into a structured record in which every item has an identifier: the recent and active alarms with their priority and the response documented in the master alarm database, the flood class, the predicted next alarms and the recommended actions with their number of past cases. build_prompt wraps the record in instructions that allow only the listed evidence and require the identifier of every item used, so that every sentence of the answer can be traced back to the data.

```
t = alarms[alarms["in_flood"]]["time"].iloc[10]
ctx = ak.llm.situation_context(test, now=t, mad=res.mad, flood_classifier=fc, flood_library=floods,
                               predictor=predictor, recommender=recommender)
print(ak.llm.OperatorAssistant().explain(ctx))          # template text; pass llm=... for a language model
prompt = ak.llm.build_prompt(ctx, task="explain")
print(prompt[:420], "...")

```

Example 10_operation/plot_02_online_assistant:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_02_online_assistant.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/10_operation/plot_02_online_assistant.ipynb)

Without a language model, the deterministic template of OperatorAssistant writes the same evidence as plain sentences with the identifiers in brackets; this is the version that the example prints. With a language model, OperatorAssistant sends the prompt to any function that takes a string and returns a string. The package contains a ready function for the Claude models, anthropic_llm, which reads the API key from an environment variable and never stores or prints it, but any provider or a local model can be plugged in. The answer of a language model is a suggestion to the operator and has no place in the automatic handling of alarms, and the identifiers make it possible to check that it says nothing the evidence does not support.

### 11.7 A common benchmark

Methods of alarm management are hard to compare, because every paper uses its own plant, its own faults and its own metrics. The benchmark function of the package runs a fixed set of tasks on any labelled alarm log with a time split: the load metrics, the nuisance filters, the suppression rules, the next-alarm predictors, flood classification and fault isolation, each with a defined metric. Running it on simulated plants with different random seeds gives the spread that a single run hides.

```
runs = 
for seed in (0, 1, 2):
    b = ak.mlops.benchmark(ak.datasets.load_plant(days=28, random_state=seed, state_based=True))
    runs.append(b.assign(seed=seed))
table = pd.concat(runs).groupby(["task", "method", "metric"])["value"].agg(["mean", "std"]).round(3)
print(table.to_string())

```

Example 10_operation/plot_03_benchmark:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_03_benchmark.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/10_operation/plot_03_benchmark.ipynb)

Over three seeds of the benchmark plant, fault isolation from the first five alarms reaches 90 percent with a standard deviation of 4 percentage points, flood classification by alignment 75 percent, and the next-alarm predictors about 25 percent top-1 and 48 percent top-3 accuracy (fig. [11.4]). The chattering filter removes 39 percent of the annunciations and, combined with the duration filter, 62 percent; the suppression rules mark 9 percent of the annunciations as predictable. The load metrics vary much more between seeds than the method metrics: the share of time in floods has a mean of 19 percent and a standard deviation of 17 percentage points, depending on how the faults of a run happen to cluster in time. A method should be judged on several runs, and a plant on more than one month.

![Figure 11.4](https://complexsystemsintelligence.github.io/alarmkit/book/figures/10_operation/plot_03_benchmark_1.png)

Figure 11.4. Mean and standard deviation of the benchmark metrics over three simulated plants.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/10_operation/plot_03_benchmark.ipynb)[Example `plot_03_benchmark.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_03_benchmark.html)

### 11.8 What the methods cannot do

The examples of this book were chosen to show the methods at work, and a reader should leave with an equally clear view of where they stop. Four limits are in the data. An alarm log records limit crossings and nothing between them, so whatever happens inside the limits is invisible to every method of chapters 6 to 8, and a fault that raises no distinctive alarm cannot be recognised from alarms. A log records what happened and not what could have: the rare, severe event for which an alarm exists may not occur once in the period analysed, and no frequency statistic can speak for such an alarm. Logs are rarely labelled, and the supervised methods owe their clean results here to a simulator that knows every fault; in a plant the labels have to be built from incident records, slowly. And a log reflects the alarm system as it was configured, so every change of limits, delays or suppression shifts the ground under the models trained before it.

Three limits are in the methods. Co-occurrence, order and even transfer entropy describe association in the recorded data. They suggest causes and do not establish them, and a suppression rule or a propagation path needs the confirmation of someone who knows the process. Probabilities returned by the models are estimates from limited histories and tend to be too confident, most of all for situations unlike the past, as section [9.6](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#training-the-network-and-reading-its-results) showed with a network that was sure and wrong. And accuracy on a benchmark plant with eleven well-separated faults says little about a plant with hundreds of failure modes; the results of this book are illustrations of method and are not promises of performance.

The last limit is one of purpose. None of the methods decides whether an alarm is needed. That depends on the consequence of the event and on the response available to the operator, which are matters of process safety and are settled in rationalisation by people. The data can show that an alarm is frequent, redundant, predictable or unanswered. They cannot show that it is unnecessary, and the alarm that has never been raised may be the most important one in the system.

### 11.9 Closing remarks

The chapters of this book followed the alarm management lifecycle from the data to the control room. The performance metrics showed what is wrong with an alarm system and that a pure count of alarms hides most of it; the nuisance filters and the design methods removed the alarms that should never have been raised and placed the remaining ones where they identify faults; correlation, temporal patterns and flood analysis described how malfunctions spread through the alarm system; prediction, diagnosis and the analysis of operator actions turned that description into support for the operator; and validation, model cards, monitoring and the online assistant showed what it takes to use the models in a plant.

Two lessons recur throughout. The first is that simple, transparent methods often perform as well as complex ones on alarm data, and that their transparency is worth more in a control room than a few percentage points of accuracy. The second is that every method changes what the operator sees, and therefore every method belongs under the same management of change as the alarm system itself. The package is built to make both lessons easy to follow: its models are scikit-learn estimators that can be compared with simple references in a few lines, and its outputs are suggestions with evidence, never silent changes to the alarm system.

Much remains open. Alarm logs of real plants are rarely labelled, and methods that learn from the few labels an operator can give in passing would make supervised diagnosis practical. The combination of alarm sequences with the process data behind them, of the alarm system with the procedures in the operating manual, and of all of these with language models that can be held to the evidence, is where the next decade of alarm management research is likely to happen. The benchmark plant and the benchmark suite of the package are offered as a common ground for that work.
