> “What is the next event?” is rarely the operator’s question. The question is how the situation will develop. Any next-event model can answer it in two ways.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_05_event_tree.html

# From the next event to scenarios: roll-outs and event trees

“What is the next event?” is rarely the operator’s question. The question is how the situation will develop. Any next-event model can answer it in two ways.

- **Roll-out**: take the most probable next event, append it, ask again. The result is one predicted scenario.

- **Event tree**: do not take only the most probable event. Open a branch for every event above a probability threshold and expand each branch. The probability of a path is the product of the probabilities along it.

The roll-out looks more decisive; the tree is more truthful. The example shows both on the alkylation log with a second-order Markov model.

In the book

The method, its parameters and the reading of the results are explained in Chapter 9, *Predicting alarms*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 9.3, [From the next event to scenarios](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#sec-9-3)

```Python
import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.prediction import [event_tree](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.event_tree.html#alarmkit.prediction.event_tree), [predict_sequence](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.predict_sequence.html#alarmkit.prediction.predict_sequence), [sequence_metrics](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.sequence_metrics.html#alarmkit.prediction.sequence_metrics)
from alarmkit.viz import [plot_event_tree](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_event_tree.html#alarmkit.viz.plot_event_tree)

alk = [ak.datasets.load_alkylation](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_alkylation.html#alarmkit.datasets.load_alkylation)()
traces = alk.episodes(by="trace", min_events=2)
n = int(0.7 * len(traces))
train, test = traces[:n], traces[n:]

```

## How good is a rolled-out scenario?

The model sees the first 1, 2 or 3 events of each test trace and predicts the next three. Three measures compare prediction and reality:

- `s1`: share of cases with at least one correctly predicted event,

- `overlap`: average share of the actual events that were predicted,

- `edit_similarity`: 1 minus the normalised edit distance, which also punishes a wrong order.

```Python
model = ak.NextAlarmPredictor(max_order=2, dedupe=True).fit(train)
cases = [[ak.patterns.run_length_compress](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.run_length_compress.html#alarmkit.patterns.run_length_compress)(e.states) for e in test]
cases = [c for c in cases if len(c) >= 5]
for k in (1, 2, 3):                                # events observed before the prediction
    pred = [[e for e, _ in [predict_sequence](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.predict_sequence.html#alarmkit.prediction.predict_sequence)(model, c[:k], horizon=3)] for c in cases]
    m = [sequence_metrics](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.sequence_metrics.html#alarmkit.prediction.sequence_metrics)(pred, [c[k:k + 3] for c in cases])
    print(k, "observed:", {key: round(v, 3) for key, v in m.items()})

```

```
1 observed: {'s1': 0.608, 'overlap': 0.293, 'edit_similarity': 0.187}
2 observed: {'s1': 0.606, 'overlap': 0.303, 'edit_similarity': 0.207}
3 observed: {'s1': 0.606, 'overlap': 0.303, 'edit_similarity': 0.2}

```

In 61 % of the cases at least one of the three predicted events occurs, on average 30 % of the actual events are predicted, and the edit similarity is 0.2. In words: the roll-out often knows *something* of what will happen and rarely the whole scenario in the right order. Seeing two or three events instead of one does not help.

## The tree of continuations

What follows alarm A235? Up to three branches per node, three levels deep, branches below 5 % are not opened.

```Python
prefix = ["A235"]
tree = [event_tree](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.event_tree.html#alarmkit.prediction.event_tree)(model, prefix, depth=3, top=3, min_probability=0.05)
print(tree[tree["leaf"]].sort_values("path_probability", ascending=False)
      [["path", "path_probability"]].head(6).round(3).to_string(index=False))
[plot_event_tree](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_event_tree.html#alarmkit.viz.plot_event_tree)(tree, prefix)
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 05 event tree](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_05_event_tree_001.png)

```
                 path  path_probability
       (O1084, O1082)             0.031
(O1084, O1085, O1084)             0.028
       (O1084, O1081)             0.028
       (O1133, O1084)             0.019
(O1085, O1084, O1085)             0.017
       (O1133, O1085)             0.017

```

Read the tree from the left. After A235 the most probable event is the operator action O1084 (0.28), then O1085 (0.13) and O1133 (0.08). The three do not add up to one: the rest of the probability is spread over many rare events. At the second level the probabilities are already small, and the printed table shows that **no complete path reaches a probability of 0.04**.

That is the message. The first response to this alarm is fairly predictable; what follows is not. A display that showed only the single most probable path would present a 3 % scenario as *the* forecast.

## Take-away

- Show predictions as a tree or a short list with probabilities.

- Path probabilities fall quickly; two or three levels are usually all that the data support.

- The functions work with every model that has `predict_proba`, including the [recurrent network](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_03_lstm.html#sphx-glr-auto-examples-08-prediction-plot-03-lstm-py).

**Total running time of the script:** (0 minutes 1.315 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
