# 10 Supporting the operator

> The alarm system exists for the operator, who has to find out what is wrong and what to do about it.

Source: https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html

## Chapter 10
Supporting the operator

The alarm system exists for the operator, who has to find out what is wrong and what to do about it. This chapter turns the methods of the previous chapters to that purpose: it isolates faults from the first alarms they raise, reads what the recurrent network learned about the alarms, maps the actions that operators take in response to alarms and recommends them in new situations, proposes operator displays that keep each scenario on one screen, and finally hands the alarm engineer a rationalisation worksheet that ranks the alarms to review.

| Lifecycle stage | Operation (F): detect, diagnose, respond; rationalisation (C): cause, consequence and corrective action of every alarm; detailed design of the HMI (D, ISA-101) |
|---|---|
| The standards ask | Every alarm has a defined operator response and enough time to carry it out; displays support the tasks of the operator, abnormal situations included; alarms are reviewed against documented criteria |
| Question | What is wrong, what did experienced operators do about it, where does the operator find what the scenario needs, and which alarms should the rationalisation team review first? |
| Input | Alarm log with labelled fault episodes; operator actions in the log; a trained sequence model; the master alarm database |
| Result | Probable fault after the first alarms; a map of the diagnostic value of the alarms; alarm-to-action links and suggested actions; scenario-based display groups; a ranked rationalisation worksheet |

### 10.1 The tasks of the operator and what data can add

The standards describe the response of the operator to an alarm as a sequence of three steps: detect that something is wrong, diagnose what it is, and respond with the corrective action [[2], [5]]. They also say what the alarm system owes the operator at each step: an alarm that can be noticed, an alarm message and a documented cause that support the diagnosis, a documented action, and enough time. The documentation is written during rationalisation, by people who know the process, before the alarm has ever been raised. The alarm log shows afterwards what happened in practice: which alarms announced which fault, in what order, what the operators did, and how the displays served them. This chapter uses that evidence at each of the three steps and then returns it to where the documentation is written. The sections follow the steps: diagnosis from the first alarms; the diagnostic value of the single alarms; the responses of the operators; the displays on which detection, diagnosis and response take place; and the worksheet for the review.

Everything in this chapter is decision support, and the same condition applies throughout. A suggestion is useful to an operator if it comes early, if it says how much experience it rests on, and if it can be checked against the process. The methods are chosen with this in mind: they are simple enough for their answers to be traced.

### 10.2 Isolating faults from the first alarms

Fault isolation from alarms is a classification problem in which time matters: the sooner the fault is named, the more time is left to act. It is the alarm-based member of the family of process-history-based diagnostic methods [[64]], and the experiments with recurrent networks showed that the first few alarms carry most of the information [[24]].

A classifier needs a fixed-length description of a sequence of varying length, and three descriptions cover the practical range. The bag of alarms is a vector with one element per alarm that is one if the alarm occurs among the first k alarms of the sequence and zero otherwise; it keeps what was raised and forgets the order. The n-gram representation adds one element for every ordered pair of consecutive alarms, so it knows that the temperature alarm came directly before the pressure alarm, at the price of many more and much rarer features. The third description lists the first k distinct alarms by position. On any of them, AlarmFaultClassifier trains a scikit-learn classifier, by default a random forest: several hundred decision trees, each grown on a random resample of the training sequences and allowed to choose its splits among a random subset of the features, voting together. A forest needs no scaling and little tuning, copes with many irrelevant features, and reports how much each alarm contributed to its splits.

AlarmFaultClassifier(representation="bag", first_k=None, estimator=None, k=3)

representation: "bag", "ngram" or "first". first_k: use only the first alarms of each sequence; train one classifier per value to see how early the fault can be named. estimator: any scikit-learn classifier in place of the forest. After fit(episodes, labels): predict, predict_proba, score, and feature_importance() for the alarms the classifier relies on.

```
rows = 
for k in (1, 2, 3, 5, 8, 12):
    for rep in ("bag", "ngram"):
        clf = ak.AlarmFaultClassifier(representation=rep, first_k=k).fit(train, train.labels)
        rows.append({"first_k": k, "representation": rep, "accuracy": clf.score(test, test.labels)})
res = pd.DataFrame(rows).pivot(index="first_k", columns="representation", values="accuracy")
print(res.round(3))
imp = ak.AlarmFaultClassifier(first_k=5).fit(train, train.labels).feature_importance().head(8)
print(imp.round(3))

```

Example 09_operator/plot_02_early_isolation:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_02_early_isolation.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/09_operator/plot_02_early_isolation.ipynb)

On the fault sequences of the benchmark plant, the first alarm alone isolates the fault in 67 percent of the test cases. Two alarms raise the accuracy to 86 percent, five to 92 percent, and eight to 94 percent, after which more alarms bring nothing (fig. [10.1]). The order of the alarms adds a little at two and three alarms and nothing later. Simple tables support the classifier: fault_signatures lists the alarms that appear in most episodes of each fault, first_out_alarms how often each alarm is the first of an episode, detection_delays how long after the onset the first alarm comes, and alarm_importance how much the accuracy of any classifier drops when an alarm is removed. The most important alarms of the forest are the coolant temperature, preheater temperature and reactor high-high temperature alarms, the entry points of the faults of the reaction section, which are the hardest to tell apart.

![Figure 10.1](https://complexsystemsintelligence.github.io/alarmkit/book/figures/09_operator/plot_02_early_isolation_1.png)

Figure 10.1. Accuracy of fault isolation from the firstkalarms of the sequence, with the bag-of-alarms and the n-gram representation.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/09_operator/plot_02_early_isolation.ipynb)[Example `plot_02_early_isolation.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_02_early_isolation.html)

For the operator, the number of alarms translates into time. In the benchmark plant the first alarm of a fault arrives a median 40 seconds after the onset, the second after less than two minutes and the fifth after about four minutes; a classifier that is right nine times out of ten after five alarms therefore gives a usable suggestion while the flood of chapter [8](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#detecting-comparing-and-classifying-alarm-floods) is still building up.

### 10.3 What the recurrent network learned

The LSTM classifier of section [9.5](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#a-recurrent-network-that-reads-alarm-sequences) is accurate, but its value for alarm management lies in its parameters. The embedding layer maps every alarm to a vector of ne numbers, and section [9.5](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#a-recurrent-network-that-reads-alarm-sequences) explained why alarms that play a similar role in the classification end up close to each other. Two further properties of the training make the map readable. An alarm that occurs in the sequences of every fault receives gradients that pull its vector in all directions, and it stays near the centre. An alarm that occurs with one fault only is pushed consistently in one direction, away from the others. The distance of an alarm from the centre therefore measures how much the alarm says about the fault.

Dörgő, Pigler and Abonyi analysed the embedding by principal component analysis [[24]]. The rows of the centred embedding matrix are projected on the directions 𝐩1,𝐩2,… of largest variance, which gives every alarm i the scores tij=𝐞i𝖳𝐩j and a place on a two-dimensional map, and Hotelling’s statistic

| Ti2=∑jtij2λj, | (10.1) |
|---|---|

with the variances λj of the scores, measures the distance of the alarm from the centre in units of the spread of each direction, as it measured the distance of a process sample from normal operation in section [5.3](https://complexsystemsintelligence.github.io/alarmkit/book/05-designing-informative-alarms.html#multivariate-and-statebased-alarms). The same analysis applies to the activities of the LSTM units at the end of the sequences. There every point is a sequence; sequences of the same fault should form a cloud, clouds that overlap are faults the network confuses, and the number of eigenvalues that are not small is the number of units the network really uses. EmbeddingAnalysis computes all three results.

EmbeddingAnalysis(model)

model: a fitted LSTMSequenceClassifier. embedding_pca(n_components=2): scores and T2 of every alarm, sorted by T2. activity_pca(X, labels): scores of the sequences on the principal components of the activities, and all eigenvalues. similarity(): similarity of the alarms from the distances of their embedding vectors; linkage(): their hierarchical clustering.

```
ea = ak.EmbeddingAnalysis(lstm)
pc = ea.embedding_pca()
print(pc.head(8).round(2))
scores, eig = ea.activity_pca(train, train.labels)
print("eigenvalues of the LSTM activities:", eig[:8].round(3))

```

Example 09_operator/plot_01_embedding:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_01_embedding.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/09_operator/plot_01_embedding.ipynb)

The alarms with the largest T2 are the mixer high temperature, the column bottom low level, the low-low suction pressure of the compressor and the high coolant temperature (fig. [10.2]); each of them is the characteristic first or second alarm of one fault. Alarms near the origin, raised by many faults alike, carry little information about which fault is active, and they are the natural candidates for a lower priority or for suppression during floods. The reading has a limit that should be stated with it: the embedding measures the value of an alarm for telling these faults apart, and an alarm near the origin may still be the only announcement of a hazard that was not among the training faults. The map is evidence for the rationalisation team and decides nothing alone. The activities of the units separate most faults into distinct clouds already in the first two principal components, and the eigenvalues of the activities fall below a sixth of the largest after the fifth component: a network with half of its sixteen units would probably do the same job.

![Figure 10.2](https://complexsystemsintelligence.github.io/alarmkit/book/figures/09_operator/plot_01_embedding_1.png)

Figure 10.2. Scores of the alarm embedding on the first two principal components, the alarms with the largestT2labelled (left), and the first two principal components of the LSTM activities at the end of the test sequences, coloured by fault (right).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/09_operator/plot_01_embedding.ipynb)[Example `plot_01_embedding.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_01_embedding.html)

The distances of the embedding vectors define a similarity of alarms that reflects their diagnostic role rather than their co-occurrence. Clustering the alarms by this similarity (fig. [10.3]) can give groups that differ from those of the similarity map of section [6.1](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#similarity-of-alarm-activity), because two alarms that rarely occur together still fall into one group if they point to the same fault.

![Figure 10.3](https://complexsystemsintelligence.github.io/alarmkit/book/figures/09_operator/plot_01_embedding_2.png)

Figure 10.3. Dendrogram of the alarms by the distance of their embedding vectors.

### 10.4 Learning from the actions of the operators

Most alarm logs also record what the operators did: setpoint changes, mode switches, valves opened manually. These events show which alarms require a response and which response experienced operators chose [[17]]. Bántay et al. mined the sequences of alarms and actions of the alkylation plant as a process and drew the map of which alarms lead to which actions [[42]]. process_map builds the map for alarms and actions together. Every event is linked to the events that follow it within a window, the links are counted, and the dependency measure of heuristic process mining,

| dep(a,b)=\|a→b\|−\|b→a\|\|a→b\|+\|b→a\|+1, | (10.2) |
|---|---|

tells an order from a coincidence: it is close to one when b follows a often and a almost never follows b, and close to zero when the two simply occur near each other in either order. An alarm that is followed by the same action with a high count and a high dependency has, in effect, a response.

```
pm = ak.operator.process_map(alk, window="5min", min_count=10)
e = pm["edges"]
print(e[(e.source_kind == "alarm") & (e.target_kind == "action")].head(8).round(2).to_string(index=False))

```

Example 09_operator/plot_03_operator_actions:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_03_operator_actions.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/09_operator/plot_03_operator_actions.ipynb)

The strongest links are clear and few (fig. [10.4]): alarm A235 is followed within five minutes by action O1084 in 99 cases with a dependency of 0.97, and A259 by O1082 in 45 cases with 0.98. Links like these are documented responses, whether or not anyone wrote them down; an alarm that is never followed by any action, on the other hand, is a candidate for removal.

![Figure 10.4](https://complexsystemsintelligence.github.io/alarmkit/book/figures/09_operator/plot_03_operator_actions_1.png)

Figure 10.4. The strongest links between alarms (left) and the operator actions that follow them within five minutes (right) in the alkylation plant. Line width is proportional to the number of cases.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/09_operator/plot_03_operator_actions.ipynb)[Example `plot_03_operator_actions.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_03_operator_actions.html)

ActionRecommender turns the history into suggestions. For every recorded action, the alarms of the preceding window form its context, and a naive Bayes model estimates the probability of each action given the current alarms. Bayes’ rule turns the question around: the probability of action u given the set A of recent alarms is proportional to how often u was taken at all, times how typical the present alarms are of the situations in which it was taken,

| P(u∣A)∝P(u)∏a∈AP(a∣u)∏a∉A(1−P(a∣u)),P(a∣u)=N(a,u)+αN(u)+2α, | (10.3) |
|---|---|

where N(u) is the number of times the action was taken, N(a,u) the number of those cases with alarm a in the context, and α a small constant that keeps a combination never seen before from getting a probability of zero. The model is called naive because it treats the alarms as independent given the action. They are not, and the probabilities are therefore too extreme, but the ranking of the actions is usually sound, every factor is a count that can be shown, and the model can be estimated from a few cases per action. Asked with the alarms of the last fifteen minutes, it returns the actions that operators took in similar situations, together with the number of past cases behind each suggestion.

ActionRecommender(window="15min", alpha=0.5)

window: how far back the alarms count as the context of an action; it should cover the usual time between an alarm and its response. alpha: the smoothing constant. fit(log) on a log with actions; recommend(recent_alarms, k) returns the k most probable actions with their probability and the number of past cases; contexts(log) returns the contexts and actions for evaluation. process_map(log, window, min_count) returns the edges with their count and dependency and the graph.

```
train, test = ak.mlops.time_split(alk, 0.7)
rec = ak.ActionRecommender(window="15min").fit(train)
Xte, yte, _ = rec.contexts(test)
keep = [i for i, x in enumerate(Xte) if x]                   # actions preceded by alarms
P = rec.predict_proba([Xte[i] for i in keep])
top3 = np.argsort(-P, axis=1)[:, :3]
hit = [rec.classes_.tolist().index(yte[i]) in top3[j] if yte[i] in rec.classes_ else False for j, i in enumerate(keep)]
print(len(keep), "actions with alarm context; top-3 hit rate", round(float(np.mean(hit)), 3))
print(rec.recommend(["A235"], k=3).round(3).to_string(index=False))

```

Example 09_operator/plot_03_operator_actions:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_03_operator_actions.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/09_operator/plot_03_operator_actions.ipynb)

Trained on the first 70 percent of the alkylation log, the recommender lists the action actually taken among its three suggestions in a third of the 4168 test actions that had alarms in their context. The figure looks modest, but the log contains 273 different actions, many of them routine moves unrelated to the alarms. The recommender is a memory of the control room, not an expert system: it suggests what was done, which is not always what should have been done, and it says how much experience lies behind each suggestion.

### 10.5 Displays that follow the scenarios

What the operator can do about a scenario also depends on where its alarms and controls are shown. Displays are usually drawn unit by unit from the piping and instrumentation diagrams, while malfunctions do not respect unit boundaries. Bántay and Abonyi made the grouping principle of the ISA-101 standard measurable [[65]]: the typical scenarios, or workflows, are the frequent sequences of alarms and operator actions; a workflow should need as few displays as possible; and a display must not exceed what an operator can oversee. In the network whose nodes are the events and whose edges are the transitions between them, weighted by how often they occur, good displays are communities: groups of events with many transitions inside and few across their borders. For a display d let Vint(d) be the weight of the transitions between its events and Vext(d) the weight of those that leave or enter it. The community coefficient of a layout,

| Φ=∑dVext(d)Vint(d), | (10.4) |
|---|---|

is small when the operator following a scenario rarely has to change display, and the design problem is to minimise it under the constraint that no display holds more events than an operator can oversee. Three plainer measures go with it: the share of all transitions that stay inside a display, the number of displays a workflow needs, and the number of display changes it causes.

```
traces = log.segment("120s", min_events=3)                 # scenarios: alarms and actions together
workflows = ak.patterns.characteristic_patterns(traces, min_count=10)
workflows = workflows[workflows["length"] >= 3]
wd = workflow_displays(workflows, unit_display)
print(len(workflows), "workflows; displays needed with the unit layout:")
print(wd["n_displays"].value_counts().sort_index().to_dict())

```

Example 09_operator/plot_05_display_design:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_05_display_design.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/09_operator/plot_05_display_design.ipynb)

In the benchmark plant, with one display per production unit and the operator commands on a display of their own, twenty of the twenty-two workflows of at least three events need two displays, and the operator changes display three times on average while following one of them.

DisplayDesigner proposes displays from the data. It partitions the transition network by maximising its modularity, a measure of how many more transitions fall inside the groups than would be expected if the transitions were placed at random; the Louvain algorithm finds such a partition by moving events between groups as long as the modularity grows. Communities that exceed the size limit are partitioned again, and those that are too small are merged into the display they are most strongly connected to.

DisplayDesigner(max_events=12, min_events=2, min_count=1, resolution=1.0, random_state=0)

max_events: the largest number of events on one display. min_events: smaller groups are merged. min_count: transitions seen fewer times are ignored. resolution: larger values give more and smaller displays. After fit(traces): display_of_, displays_ with the internal and external weight and the ratio of every display, coefficient_; compare(existing, workflows) sets an existing layout against the proposed one. workflow_displays(workflows, layout) counts the displays and changes of every workflow, and display_coefficient(graph, layout) evaluates any layout.

```
designer = ak.DisplayDesigner(max_events=12, min_events=3, min_count=5).fit(traces)
print(designer.compare(unit_display, workflows).round(2))
print(designer.displays_[["events", "ratio", "members"]].to_string())

```

Example 09_operator/plot_05_display_design:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_05_display_design.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/09_operator/plot_05_display_design.ipynb)

With at most twelve events per display, seven displays replace the twelve; the share of transitions that stay inside a display rises from 12 to 56 percent, and 73 percent of the workflows fit on a single display instead of 9 percent (fig. [10.5]). The proposed displays are scenario displays: one collects the alarms of a compressor trip with the restart command, another the reflux alarms of the column, the decanter level and the command that starts the spare pump. They do not replace the unit displays, which the operator needs for normal operation; they are candidates for the overview displays of abnormal situations, to be judged by the people who will use them.

![Figure 10.5](https://complexsystemsintelligence.github.io/alarmkit/book/figures/09_operator/plot_05_display_design_1.png)

Figure 10.5. Transitions between events, ordered and framed by display, for the layout with one display per production unit (left) and for the proposed displays (right). Dark cells outside the frames are transitions that force the operator to change display.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/09_operator/plot_05_display_design.ipynb)[Example `plot_05_display_design.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_05_display_design.html)

### 10.6 The rationalisation worksheet

Rationalisation is the review of every alarm against the requirements of the alarm philosophy: is there a defined response, is the priority right, is the limit right, is the alarm a duplicate [[5], [7]]. It is done by a team around a table, alarm by alarm, and the data should tell the team where to start. rationalization_worksheet collects the evidence of the previous chapters in one table: the share of the load, the chatter index, the share of fleeting annunciations, the longest duration, the share of annunciations followed by an action, the most similar alarm if the similarity exceeds a threshold, the configuration of the master alarm database, concrete suggestions, and a review score that orders the alarms. The suggestions are rules applied to these columns, each traceable to its chapter: a chatter index above the cut-off suggests a deadband or an off-delay (chapter [4](https://complexsystemsintelligence.github.io/alarmkit/book/04-nuisance-alarms-chattering-fleeting-and.html#nuisance-alarms-chattering-fleeting-and-standing)), a majority of fleeting annunciations an on-delay, a duration beyond a day a stale alarm, a similarity above the threshold a redundant pair (chapter [6](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#finding-related-alarms-and-the-paths-of-propagation)), a frequent alarm almost never followed by an action a missing response, and an alarm absent from the master alarm database an alarm that was never rationalised. The review score adds up ten times the share of the load, the chatter index relative to its cut-off, limited to three, and one point each for redundancy and staleness. It is a deliberately plain sum whose only purpose is the order of the agenda, and the weights can be argued with.

rationalization_worksheet(log, mad=None, similarity_threshold=0.8, chatter_cutoff=0.05, stale_hours=24.0, action_window="60s", tau=1200.0)

mad: the master alarm database; with it the worksheet shows the priority and flags alarms that are not in it or were never raised. The thresholds are those of the suggestions. action_window: an annunciation counts as answered if an operator action follows within this time. Returns one row per alarm, sorted by review_score.

```
ws = ak.rationalization.rationalization_worksheet(res.log, res.mad)
cols = ["alarm", "count", "share", "chatter_index", "max_duration_h", "redundant_with", "suggestions"]
print(ws.head(8)[cols].round(3).to_string(index=False))

```

Example 09_operator/plot_04_rationalization:[gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_04_rationalization.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/09_operator/plot_04_rationalization.ipynb)

On the non-rationalised benchmark plant the worksheet puts the low feed flow alarm first: it causes 29 percent of all annunciations on its own (fig. [10.6]). The compressor current alarm follows with the suggestion to add a deadband or an off-delay, the low compressor current and the low-low suction pressure are flagged as redundant with a similarity of 0.90, and the decanter temperature alarm, active for 130 hours at a stretch, is flagged as stale. These are the artefacts configured into the simulator, found without knowing them in advance; on a real plant the same table is the agenda of the first rationalisation meeting.

![Figure 10.6](https://complexsystemsintelligence.github.io/alarmkit/book/figures/09_operator/plot_04_rationalization_1.png)

Figure 10.6. Review score of the alarms of the non-rationalised benchmark plant: the order in which the rationalisation team should review them.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/alarmkit/blob/gh-pages/notebooks/auto_examples/09_operator/plot_04_rationalization.ipynb)[Example `plot_04_rationalization.py` in the gallery](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_04_rationalization.html)

### 10.7 Choosing and combining the tools

The tools of this chapter answer different questions and need different data (table [10.1]), and the data decide what can be done. Fault isolation and the analysis of the network need episodes whose cause is known. A simulator provides them without effort; a plant provides them only if incidents are recorded with their times and causes, and a library of a few dozen labelled episodes is a realistic first goal. The process map and the recommender need operator actions in the log, which most modern control systems record. The display design needs alarms and actions in common traces. The worksheet needs only the alarm log, and gains from the master alarm database.

The results differ in how directly they may be used. The worksheet and the display proposal go to people who review them at a table, and an imperfect suggestion costs a few minutes of a meeting. A fault named on the operator’s screen during an upset, or a recommended action, acts in real time on a safety-related task. For these the conditions of section [9.8](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#choosing-a-predictor) apply with more force: tested on later data, shown with the cases behind them, silent when the situation is unlike the past, and never a substitute for the documented response.

Table 10.1. The operator-support tools of this chapter: what they need, what they return, and who uses the result.

| Tool | Needs | Returns | Used by |
|---|---|---|---|
| AlarmFaultClassifier | labelled fault episodes | probable fault afterkalarms; important alarms | operator (suggestion); engineer (how early can each fault be named) |
| EmbeddingAnalysis | a trained LSTM classifier | map andT2of the alarms; separation of the faults | engineer: priorities, candidates for suppression |
| process_map | alarms and actions | alarm-to-action links with count and dependency | engineer: documented and missing responses |
| ActionRecommender | alarms and actions | probable actions with past cases | operator (suggestion); training of new operators |
| DisplayDesigner | traces of alarms and actions | display groups; comparison with a layout | HMI designer |
| rationalization_worksheet | alarm log; master alarm database | evidence, suggestions and review order per alarm | rationalisation team |
