> Remove immediate repetitions: a a b b b a → a b a. Finding recurring patterns by compression From the next event to scenarios: roll-outs and event trees

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.run_length_compress.html

# alarmkit.patterns.run_length_compress

alarmkit.patterns.run_length_compress(*seq*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#run_length_compress)

Remove immediate repetitions: `aabbba` → `aba`.

```
>>> run_length_compress(list("aabbba"))
['a', 'b', 'a']

```

## Examples using `alarmkit.patterns.run_length_compress`

!

[Finding recurring patterns by compression](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_05_compression.html)

Finding recurring patterns by compression

!

[From the next event to scenarios: roll-outs and event trees](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_05_event_tree.html)

From the next event to scenarios: roll-outs and event trees
