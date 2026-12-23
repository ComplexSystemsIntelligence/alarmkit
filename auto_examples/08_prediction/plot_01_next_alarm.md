> The simplest way to predict the next alarm is to look up what followed the same alarms in the past. Two predictors built on this idea are compared. The Markov model counts.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_01_next_alarm.html

# What comes next? Predicting the next event of a sequence

The simplest way to predict the next alarm is to look up what followed the same alarms in the past. Two predictors built on this idea are compared.

- The **Markov model** counts. Order 1 asks “what followed the last event?”, order 3 “what followed the last three events?”. A long context is specific but rarely seen, so the model mixes the answers of all orders and falls back on the shorter contexts when the longer one is unknown.

- The **progression predictor** searches. It aligns the events seen so far with a library of past episodes and reports how the most similar ones continued, several steps ahead.

Both are tested on the alkylation log (alarms `A...` and operator actions `O...`). The first 70 % of the traces are the past, the last 30 % the future. Accuracy is given as *top-k*: is the true next event among the k most probable predictions? An operator can read a list of three.

In the book

The method, its parameters and the reading of the results are explained in Chapter 9, *Predicting alarms*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 9.2, [The next alarm of a sequence](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#sec-9-2)

```Python
import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.prediction import [next_event_dataset](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.next_event_dataset.html#alarmkit.prediction.next_event_dataset), [top_k_accuracy](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.top_k_accuracy.html#alarmkit.prediction.top_k_accuracy)
from alarmkit.viz import [PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)

alk = [ak.datasets.load_alkylation](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_alkylation.html#alarmkit.datasets.load_alkylation)()
traces = alk.episodes(by="trace", min_events=2)
n = int(0.7 * len(traces))
train, test = traces[:n], traces[n:]

```

## Three models, one test

`next_event_dataset` turns every trace into (events so far, next event) pairs. `dedupe=True` removes immediate repetitions, so the models are not rewarded for predicting that a repeating alarm repeats.

```Python
Xte, yte = [next_event_dataset](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.next_event_dataset.html#alarmkit.prediction.next_event_dataset)(test, max_prefix=10, dedupe=True)
Xtr, ytr = [next_event_dataset](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.next_event_dataset.html#alarmkit.prediction.next_event_dataset)(train, max_prefix=10, dedupe=True)
rows = 
for name, model in (("Markov order 1", ak.NextAlarmPredictor(max_order=1, dedupe=True)),
                    ("Markov order 3", ak.NextAlarmPredictor(max_order=3, dedupe=True)),
                    ("Progression", ak.ProgressionPredictor())):
    model.fit(train) if name == "Progression" else model.fit(Xtr, ytr)
    P = model.predict_proba(Xte)
    acc = {f"top{k}": [top_k_accuracy](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.top_k_accuracy.html#alarmkit.prediction.top_k_accuracy)(model, Xte, yte, k, proba=P) for k in (1, 3, 5)}
    rows.append({"model": name, **acc})
print([pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(rows).round(3).to_string(index=False))

```

```
         model  top1  top3  top5
Markov order 1 0.309 0.503 0.601
Markov order 3 0.300 0.496 0.605
   Progression 0.241 0.403 0.433

```

How to read these numbers:

- **31 % exact, 50 % in the top three, 60 % in the top five.** The log has hundreds of different events, so a blind guess would be right in well under 1 % of the cases. The short list is useful; the single guess is not reliable.

- **Order 3 is not better than order 1.** The traces are short, and a context of three events has usually been seen too rarely to be trusted. More memory helps only when there are data to fill it.

- **The progression predictor scores lower** (24 %). It is not built to win this test: it returns whole continuations taken from real episodes.

## A predicted progression

The first two events of a test trace are shown to the progression predictor, and it returns the expected events of the following steps.

```Python
pp = ak.ProgressionPredictor(horizon=4).fit(train)
prefix = test[5].states[:3]
print("observed:", prefix)
cont = pp.continuation(prefix)                  # alarms expected in the next steps
print(cont.groupby("step").head(2).round(2).to_string(index=False))
d = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(rows).set_index("model")
ax = d.plot.bar(color=[PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)[:3], figsize=(6, 3.2), rot=0)
ax.set_ylabel("accuracy")
ax.set_ylim(0, 1)
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 01 next alarm](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_01_next_alarm_001.png)

```
observed: ['A309', 'A330']
 step alarm  probability
    1  A309         0.43
    1  A183         0.22
    2  A183         1.00

```

After the alarm pair A309, A330 the library says: most often A309 returns (43 % of the matching episodes), otherwise A183 follows; and one step later A183 in every matching episode. This is the kind of answer an operator can check: “in the past, episodes that began like this continued so”.

## Take-away

- Start with a Markov model of order 1 or 2. It is the baseline every other predictor has to beat, and on short traces it is hard to beat.

- Report top-3 or top-5 accuracy and show a short list.

- For what happens beyond the next step, see [event trees](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_05_event_tree.html#sphx-glr-auto-examples-08-prediction-plot-05-event-tree-py).

**Total running time of the script:** (3 minutes 28.371 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
