> All (prefix, next state) pairs of a collection of sequences. What comes next? Predicting the next event of a sequence

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.next_event_dataset.html

# alarmkit.prediction.next_event_dataset

alarmkit.prediction.next_event_dataset(*sequences*, *min_prefix=1*, *max_prefix=None*, *dedupe=False*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#next_event_dataset)

All (prefix, next state) pairs of a collection of sequences.

```
>>> X, y = next_event_dataset([["a", "b", "c"]])
>>> X, y
([['a'], ['a', 'b']], ['b', 'c'])

```

## Examples using `alarmkit.prediction.next_event_dataset`

!

[What comes next? Predicting the next event of a sequence](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_01_next_alarm.html)

What comes next? Predicting the next event of a sequence
