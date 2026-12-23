> Grammar-based (Re-Pair) compression of alarm sequences. The most frequent adjacent pair of symbols in the whole collection is repeatedly replaced by a new symbol until no pair occurs min_count times.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.compress.html

# alarmkit.patterns.compress

alarmkit.patterns.compress(*sequences*, *min_count=2*, *max_rules=500*, *dedupe=True*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#compress)

Grammar-based (Re-Pair) compression of alarm sequences.

The most frequent adjacent pair of symbols in the whole collection is repeatedly replaced by a new symbol until no pair occurs `min_count` times. The rules of the grammar are the characteristic sub-sequences of the collection; the compressed sequences are short descriptions of each episode as a chain of such blocks. This parameter-free compression is the first step of the progression prediction of Bántay et al. (I&ECR 2023).

Returns:

**compressed**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)

Sequences over original symbols and rule symbols (`"R0"`, `"R1"`, …).

**grammar**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Rule symbol → expansion (tuple of original symbols).

## Examples using `alarmkit.patterns.compress`

!

[Finding recurring patterns by compression](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_05_compression.html)

Finding recurring patterns by compression
