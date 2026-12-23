> Tree of the probable continuations of a sequence (Abonyi et al., Complexity 2021).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.event_tree.html

# alarmkit.prediction.event_tree

alarmkit.prediction.event_tree(*model*, *prefix*, *depth=3*, *top=3*, *min_probability=0.05*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#event_tree)

Tree of the probable continuations of a sequence (Abonyi et al., Complexity 2021).

Instead of a single predicted sequence, the output of a next-event model is read as a transition probability distribution: every event with a probability of at least `min_probability` (at most `top` per node) opens a branch, and the probability of a path is the product of the transition probabilities along it. Branches whose path probability falls below `min_probability` are not expanded. The tree shows the operator not only the most likely scenario but also the unlikely, possibly dangerous ones.

Returns:

[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

One row per node: `path` (tuple of predicted events), `event`, `depth`, `probability` (of the transition), `path_probability`, `parent` (path of the parent node), `leaf`.

```
>>> :obj:`m` = :obj:`NextAlarmPredictor`\(max_order=1, backoff=0.0):obj:`.fit`\([["a", "b", "c"]] * 3 + [["a", "d", "e"]])
    ..

```

```
>>> :obj:`t` = :obj:`event_tree`\(:obj:`m`, ["a"], depth=2, min_probability=0.1)
    ..

```

```
>>> :obj:`t`\[:obj:`t`\["depth"] == 1][["event", "probability"]]:obj:`.values.tolist`\()
    ..

```

[[‘b’, 0.75], [‘d’, 0.25]]

## Examples using `alarmkit.prediction.event_tree`

!

[From the next event to scenarios: roll-outs and event trees](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_05_event_tree.html)

From the next event to scenarios: roll-outs and event trees
