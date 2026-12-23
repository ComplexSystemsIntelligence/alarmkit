> Directly-follows map of alarms and operator actions (heuristic process mining). Within each trace (or the whole log) every event is linked to the next event that follows within window.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.process_map.html

# alarmkit.operator.process_map

alarmkit.operator.process_map(*data*, *window='5min'*, *min_count=3*, *kinds=('alarm','warning','action')*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/operator.html#process_map)

Directly-follows map of alarms and operator actions (heuristic process mining).

Within each trace (or the whole log) every event is linked to the next event that follows within `window`. The dependency measure $(|a\to b|-|b\to a|)/(|a\to b|+|b\to a|+1)$ separates real causal order from coincidence.

Returns:

[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)`with``edges` (DataFrame: `source`, `target`, `count`, dependency,

`source_kind`, `target_kind`) `and``graph` ([`networkx.DiGraph`](https://networkx.org/documentation/stable/reference/classes/digraph.html#networkx.DiGraph)).

## Examples using `alarmkit.operator.process_map`

!

[One readable process model per scenario](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_06_log_partition.html)

One readable process model per scenario

!

[What do the operators do when an alarm comes?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_03_operator_actions.html)

What do the operators do when an alarm comes?
