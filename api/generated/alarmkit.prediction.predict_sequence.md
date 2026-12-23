> Roll a next-event model forward: the most probable continuation of prefix. model is any classifier of prefixes with predict_proba and classes_ (NextAlarmPredictor, ProgressionPredictor, or LSTMSequenceClassifier trained on…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.predict_sequence.html

# alarmkit.prediction.predict_sequence

alarmkit.prediction.predict_sequence(*model*, *prefix*, *horizon=5*, *stop=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#predict_sequence)

Roll a next-event model forward: the most probable continuation of `prefix`.

`model` is any classifier of prefixes with `predict_proba` and `classes_` ([`NextAlarmPredictor`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.NextAlarmPredictor.html#alarmkit.prediction.NextAlarmPredictor), [`ProgressionPredictor`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.ProgressionPredictor.html#alarmkit.prediction.ProgressionPredictor), or [`LSTMSequenceClassifier`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.LSTMSequenceClassifier.html#alarmkit.prediction.LSTMSequenceClassifier) trained on (prefix, next event) pairs). At every step the most probable next event is appended to the sequence and the model is asked again, which turns a next-event model into a predictor of whole operation sequences (Dörgő & Abonyi, 2019).

Returns the predicted events with the probability of each step; the prediction ends after `horizon` steps or at the event `stop`.

```
>>> m = NextAlarmPredictor(max_order=2).fit([["a", "b", "c", "d"]] * 3)
>>> [e for e, _ in predict_sequence(m, ["a"], horizon=3)]
['b', 'c', 'd']

```

## Examples using `alarmkit.prediction.predict_sequence`

!

[From the next event to scenarios: roll-outs and event trees](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_05_event_tree.html)

From the next event to scenarios: roll-outs and event trees
