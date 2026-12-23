> A collection of Episode objects (traces, floods, fault scenarios). Apply func(Episode) -> Episode to every episode.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.EpisodeSet.html

# alarmkit.log.EpisodeSet

classalarmkit.log.EpisodeSet(*episodes*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#EpisodeSet)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A collection of [`Episode`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.Episode.html#alarmkit.log.Episode) objects (traces, floods, fault scenarios).

Examples

```
>>> es = EpisodeSet.from_sequences([["a", "b"], ["a", "c", "b"]], labels=["F1", "F2"])
>>> len(es), es.alphabet, es.labels
(2, ['a', 'b', 'c'], ['F1', 'F2'])

```

map(*func*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#EpisodeSet.map)

Apply `func(Episode)->Episode` to every episode.
