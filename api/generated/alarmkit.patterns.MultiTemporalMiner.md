> Frequent multi-temporal patterns of alarm (and action/fault) events. Maximum gap of the before predicate (thesis: 20 min for the VAc simulator, 2 min for the SWaT tank).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.MultiTemporalMiner.html

# alarmkit.patterns.MultiTemporalMiner

classalarmkit.patterns.MultiTemporalMiner(*window='10min'*, *min_support=0.1*, *min_confidence=0.2*, *min_count=2*, *max_length=5*, *relations=('E','B','D','O')*, *tolerance=0.0*, *max_duration=None*, *start_states=None*, *states=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#MultiTemporalMiner)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Frequent multi-temporal patterns of alarm (and action/fault) events.

Parameters:

**window**time-like

Maximum gap of the *before* predicate (thesis: 20 min for the VAc simulator, 2 min for the SWaT tank).

**min_support**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Minimum normalised support (thesis: 0.1).

**min_confidence**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Minimum confidence of the sequence (thesis: 0.2).

**min_count**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Minimum absolute support (number of supporting first activations).

**max_length**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Maximum number of transitions $k$.

**relations**[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Predicates to use (default all four).

**tolerance**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Seconds within which two starts/ends count as equal.

**max_duration**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Clip the end of long-standing events (s) so that they do not “contain” everything that follows.

**start_states**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list), `optional`

Mine only patterns that start with these states (e.g. the faults or `"NORMAL"`).

**states**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list), `optional`

Restrict the alphabet.

Attributes:

**patterns_**`DataFrame`

`pattern`, `states`, `relations`, `k`, `count`, `support`, `transition_confidence`, `confidence`, `improvement`.

**state_counts_**`Counter`

Examples

```
>>> import pandas as pd
>>> df = pd.DataFrame({"alarm": ["a", "b", "a", "b", "c"], "start": [0, 5, 100, 104, 300],
...                    "end": [3, 9, 103, 110, 305]})
>>> m = MultiTemporalMiner(window=10, min_support=0.5, min_confidence=0.5).fit(AlarmLog(df))
>>> m.patterns_.query("k == 1")[["pattern", "count", "confidence"]].values.tolist()
[['a -B-> b', 2, 1.0]]

```

fit(*X*, *y=None*, *constraint=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#MultiTemporalMiner.fit)

Mine the patterns of an `AlarmLog` (`trace` column respected) or an `EpisodeSet`.

`constraint(states,relations)->bool` can veto candidate patterns (used by the hierarchical miner).

instance_times(*states*, *relations*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#MultiTemporalMiner.instance_times)

Start, end and span (s) of the matching chains — the time distribution of a pattern.

instances(*states*, *relations*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#MultiTemporalMiner.instances)

(first event, last event) index pairs of the chains that match a pattern (in the fitted data).

pair_support()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#MultiTemporalMiner.pair_support)

Support of the 1-length patterns summed over the predicates (heat map of Fig. 4.8).

starting_with(*states*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#MultiTemporalMiner.starting_with)

Patterns whose first state is one of `states` (e.g. the fault events).
