> The standards require a defined operator response for every alarm. The log of a plant that records operator actions shows what the response is in practice.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_03_operator_actions.html

# What do the operators do when an alarm comes?

The standards require a defined operator response for every alarm. The log of a plant that records operator actions shows what the response is in practice.

Two tools read it.

- The **process map** links every alarm to the actions that follow it within five minutes. Two numbers describe a link: the *count*, and the *dependency*, which is near 1 when the action follows the alarm and almost never the other way round, and near 0 when the two merely occur close to each other.

- The **recommender** answers: given the alarms of the last 15 minutes, which actions did operators take in such situations? It is a naive Bayes model, which counts how often each alarm was present when each action was taken.

The data are the alarms (`A...`) and operator actions (`O...`) of the alkylation plant.

In the book

The method, its parameters and the reading of the results are explained in Chapter 10, *Supporting the operator*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 10.4, [Learning from the actions of the operators](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#sec-10-4)

```Python
import matplotlib.pyplot as plt
import numpy as np

import alarmkit as ak
from alarmkit.viz import [plot_process](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_process.html#alarmkit.viz.plot_process)

alk = [ak.datasets.load_alkylation](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_alkylation.html#alarmkit.datasets.load_alkylation)()

```

## Which alarms are answered, and how?

```Python
pm = [ak.operator.process_map](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.process_map.html#alarmkit.operator.process_map)(alk, window="5min", min_count=10)
e = pm["edges"]
print(e[(e.source_kind == "alarm") & (e.target_kind == "action")].head(8).round(2).to_string(index=False))
[plot_process](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_process.html#alarmkit.viz.plot_process)(e, top_edges=30)

```

![plot 03 operator actions](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_03_operator_actions_001.png)

```
source target  count  dependency source_kind target_kind
  A235  O1084     99        0.97       alarm      action
  A240  O1084     62        0.81       alarm      action
  A259  O1082     45        0.98       alarm      action
  A235  O1085     43        0.93       alarm      action
  A240  O1085     37        0.70       alarm      action
  A235  O1133     23        0.88       alarm      action
  A256  O1084     19        0.77       alarm      action
  A259  O1080     19        0.86       alarm      action

<Axes: >

```

A few links stand out. Alarm **A235** is followed by action **O1084** in 99 cases with a dependency of 0.97, and A259 by O1082 in 45 cases with 0.98. These are responses as firm as a written procedure. A235 is also followed by O1085 and O1133: the response is a small set of actions, not a single one.

In the figure, alarms are on the left and actions on the right, and the width of a line is the number of cases. Alarms with no line to any action are missing from it, and they are the interesting ones for rationalisation: an alarm that nobody answers either needs no response, and then it should not be an alarm, or its response is not being carried out.

## Recommending actions

The recommender is trained on the first 70 % of the log and tested on the rest. A test action counts as a hit if it is among the three suggestions made from the alarms that preceded it.

```Python
train, test = [ak.mlops.time_split](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.time_split.html#alarmkit.mlops.time_split)(alk, 0.7)
rec = ak.ActionRecommender(window="15min").fit(train)
Xte, yte, _ = rec.contexts(test)
keep = [i for i, x in enumerate(Xte) if x]                   # actions preceded by alarms
P = rec.predict_proba([Xte[i] for i in keep])
top3 = [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-P, axis=1)[:, :3]
hit = [rec.classes_.tolist().index(yte[i]) in top3[j] if yte[i] in rec.classes_ else False for j, i in enumerate(keep)]
print(len(keep), "actions with alarm context; top-3 hit rate", round(float([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(hit)), 3))
print(rec.recommend(["A235"], k=3).round(3).to_string(index=False))
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

```
4168 actions with alarm context; top-3 hit rate 0.336
action  probability  past_cases
 O1084        0.296        2157
 O1085        0.185        1611
 O1133        0.117        1241

```

The hit rate is 34 % over 4168 test actions, with 273 different actions to choose from. Many actions in a log are routine moves that have nothing to do with the alarms before them, so this is a lower bound on the usefulness for alarm-driven actions.

The last table is what an operator would see after alarm A235: three suggested actions with their probabilities and the number of past cases behind each. The `past_cases` column matters as much as the probability. A suggestion backed by two thousand cases and one backed by five are different things.

## Take-away

- Strong alarm-to-action links are the *de facto* responses; write them into the alarm documentation after review.

- Alarms without any following action are candidates for removal.

- The recommender repeats what was done, which is not always what should have been done. Use it as a memory of the control room, and for training.

**Total running time of the script:** (1 minutes 38.014 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
