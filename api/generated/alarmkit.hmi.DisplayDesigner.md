> Propose operator displays from the event scenarios of a log. The transition network of the scenarios is partitioned by modularity maximisation;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.hmi.DisplayDesigner.html

# alarmkit.hmi.DisplayDesigner

classalarmkit.hmi.DisplayDesigner(*max_events=12*, *min_events=2*, *min_count=1*, *resolution=1.0*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/hmi.html#DisplayDesigner)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Propose operator displays from the event scenarios of a log.

The transition network of the scenarios is partitioned by modularity maximisation; a community with more than `max_events` events (the cognitive limit $C$ of a display) is partitioned again, and communities with fewer than `min_events` events are merged into the display they are most strongly connected to.

Parameters:

**max_events**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Largest number of events on one display.

**min_events**[`int`](https://docs.python.org/3/builtins/functions.html#int)

**min_count**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Transitions seen fewer times are ignored.

**resolution**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Resolution of the modularity (larger: more, smaller displays).

**random_state**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Attributes:

**graph_**[`networkx.DiGraph`](https://networkx.org/documentation/stable/reference/classes/digraph.html#networkx.DiGraph)

**display_of_**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Proposed display (`"D1"`, `"D2"`, …) of every event, numbered by decreasing traffic.

**displays_**`DataFrame`

`events`, `internal`, `external`, `ratio` and `members`.

**coefficient_**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Examples

```
>>> seqs = [["a", "b", "c"]] * 5 + [["x", "y", "z"]] * 5 + [["c", "x"]]
>>> d = DisplayDesigner(max_events=3, min_events=1).fit(seqs)
>>> sorted(sorted(m) for m in d.displays_["members"])
[['a', 'b', 'c'], ['x', 'y', 'z']]

```

compare(*existing*, *workflows=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/hmi.html#DisplayDesigner.compare)

Existing against proposed assignment: displays, coefficient and, with workflows, displays per workflow.
