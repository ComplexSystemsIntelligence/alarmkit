> Multi-temporal patterns of alarms, hierarchical mining, suppression rules and compression. A multi-temporal pattern connects alarm states by temporal predicates (Dörgő & Abonyi, IEEE Access 2018; Károly & Abonyi, SMC 2016):

Source: https://complexsystemsintelligence.github.io/alarmkit/api/patterns.html

# Temporal patterns and suppression

Multi-temporal patterns of alarms, hierarchical mining, suppression rules and compression.

A multi-temporal pattern connects alarm states by temporal predicates (Dörgő & Abonyi, IEEE Access 2018; Károly & Abonyi, SMC 2016):

```python
s0 =R1=> s1 =R2=> s2 ...,   R in {E, B, D, O}

```

For an ordered pair of events $e_1, e_2$ ($t^s_1\le t^s_2$):

- **E** (equal): they start and end together (within `tolerance`);

- **D** (during): $e_2$ lies within $e_1$ ($t^e_2\le t^e_1$);

- **O** (overlap): $t^s_2 < t^e_1 < t^e_2$;

- **B** (before): $0\le t^s_2-t^e_1\le w$.

The *support* of a pattern is the number of distinct activations of its first state that start a matching chain of events, normalised by the count of the most frequent state; the *transition confidence*$P(s_k\mid\Phi_{k-1})$ is the ratio of the supports of the pattern and its prefix, the *confidence* of the sequence their product along the chain (thesis eqs. 4.1–4.7). Patterns whose last transition is highly confident turn into alarm suppression rules: an alarm that is predicted with high confidence by the alarms before it carries little new information for the operator.

Multi-temporal and hierarchical sequence mining, suppression rules, grammar compression.

## Classes

| [`MultiTemporalMiner`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.MultiTemporalMiner.html#alarmkit.patterns.MultiTemporalMiner)([window, min_support, ...]) | Frequent multi-temporal patterns of alarm (and action/fault) events. |
|---|---|
| [`HierarchicalTemporalMiner`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.HierarchicalTemporalMiner.html#alarmkit.patterns.HierarchicalTemporalMiner)(hierarchy[, ...]) | Multi-temporal mining over the levels of the plant hierarchy (thesis, ch. |
| [`SuppressionRules`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.SuppressionRules.html#alarmkit.patterns.SuppressionRules)([min_confidence, ...]) | Alarm suppression rules from multi-temporal patterns (thesis, ch. |

## Functions

| [`relation`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.relation.html#alarmkit.patterns.relation)(st1, et1, st2, et2, window[, tolerance]) | Temporal predicate of two events with `st1<=st2`(times in seconds), or `None`. |
|---|---|
| [`add_fault_events`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.add_fault_events.html#alarmkit.patterns.add_fault_events)(log, faults[, name, prefix]) | Insert the known faults as events (`kind="event"`) so that patterns can start with them. |
| [`compress`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.compress.html#alarmkit.patterns.compress)(sequences[, min_count, max_rules, ...]) | Grammar-based (Re-Pair) compression of alarm sequences. |
| [`run_length_compress`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.run_length_compress.html#alarmkit.patterns.run_length_compress)(seq) | Remove immediate repetitions: `aabbba` → `aba`. |
| [`characteristic_patterns`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.characteristic_patterns.html#alarmkit.patterns.characteristic_patterns)(sequences[, min_count]) | Characteristic sub-sequences found by [`compress()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.compress.html#alarmkit.patterns.compress), with their frequency. |
| [`pattern_string`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.pattern_string.html#alarmkit.patterns.pattern_string)(states, relations) | `("a","b","c"),("B","O")` → `"a-B->b-O->c"`. |
| [`partition_log`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.partition_log.html#alarmkit.patterns.partition_log)(sequences[, patterns, ...]) | Partition a log into sub-logs by its frequent patterns (Bántay & Abonyi, 2023). |
| [`transition_times`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.transition_times.html#alarmkit.patterns.transition_times)(log, source, target[, window]) | Delays between the activations of `source` and the next activation of `target`. |

## Constants

| [`RELATIONS`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.RELATIONS.html#alarmkit.patterns.RELATIONS) | Built-in immutable sequence. |
|---|---|
