> Partition a log into sub-logs by its frequent patterns (Bántay & Abonyi, 2023). A process model of a whole alarm and event log is a “spaghetti”: too many variants are mixed in it.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.partition_log.html

# alarmkit.patterns.partition_log

alarmkit.patterns.partition_log(*sequences*, *patterns=None*, *min_count=20*, *top=None*, *mode='sequence'*, *min_event_share=0.0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#partition_log)

Partition a log into sub-logs by its frequent patterns (Bántay & Abonyi, 2023).

A process model of a whole alarm and event log is a “spaghetti”: too many variants are mixed in it. The traces that contain the same frequent pattern, however, describe the same operating scenario, and the sub-log they form gives a small, readable process model. Every pattern defines one sub-log; a trace may belong to several of them.

Parameters:

**sequences**`EpisodeSet` or [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of``sequences`

**patterns**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of``sequences` or `DataFrame`, `optional`

The patterns that define the sub-logs; by default the characteristic patterns of [`characteristic_patterns()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.characteristic_patterns.html#alarmkit.patterns.characteristic_patterns) with `min_count`.

**top**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Keep only the `top` patterns of the largest sub-logs.

**mode**{“sequence”, “itemset”}

`"sequence"`: a trace belongs to the sub-log if it contains the pattern as a contiguous sequence; `"itemset"`: if it contains all events of the pattern, in any order (the key events of the paper).

**min_event_share**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Events that occur in a smaller share of the traces of a sub-log are removed from it (the infrequent-event filter of the paper), which is what makes the process model of the sub-log simple.

Returns:

([`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame), [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict))

The table of the sub-logs (`pattern`, `length`, `traces`, `share` of the traces, `events`, `distinct_events`, `variants`) and a dictionary from the pattern string to the sub-log (the list of its, possibly filtered, traces).

```
>>> :obj:`table`, :obj:`parts` = :obj:`partition_log`\([["a", "b", "c"], ["a", "b"], ["x", "y"], ["x", "y", "a", "b"]], min_count=2)
    ..

```

```
>>> :obj:`table`\[["pattern", "traces"]]:obj:`.values.tolist`\()
    ..

```

[[‘a > b’, 3], [‘x > y’, 2]]

## Examples using `alarmkit.patterns.partition_log`

!

[One readable process model per scenario](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_06_log_partition.html)

One readable process model per scenario
