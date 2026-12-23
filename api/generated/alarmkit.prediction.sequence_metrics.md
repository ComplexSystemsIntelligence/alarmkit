> Scores of predicted against actual continuations (Abonyi et al., 2021). predicted and actual are lists of sequences.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.sequence_metrics.html

# alarmkit.prediction.sequence_metrics

alarmkit.prediction.sequence_metrics(*predicted*, *actual*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#sequence_metrics)

Scores of predicted against actual continuations (Abonyi et al., 2021).

`predicted` and `actual` are lists of sequences. `s1` is the share of cases with at least one correctly predicted event, `overlap` the mean share of the actual events that were predicted (order ignored), and `edit_similarity` the mean of [`sequence_similarity()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.sequence_similarity.html#alarmkit.prediction.sequence_similarity).

```
>>> sequence_metrics([["a", "b"], ["x"]], [["a", "c"], ["y"]])
{'s1': 0.5, 'overlap': 0.25, 'edit_similarity': 0.25}

```

## Examples using `alarmkit.prediction.sequence_metrics`

!

[From the next event to scenarios: roll-outs and event trees](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_05_event_tree.html)

From the next event to scenarios: roll-outs and event trees
