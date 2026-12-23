> Alarm floods of an alarm log (ISA-18.2 definition). A flood starts when the number of annunciations in the trailing window reaches threshold (10 per 10 minutes).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.detect_floods.html

# alarmkit.floods.detect_floods

alarmkit.floods.detect_floods(*log*, *threshold=10*, *window='10min'*, *end_threshold=None*, *resolution='1min'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/floods.html#detect_floods)

Alarm floods of an alarm log (ISA-18.2 definition).

Parameters:

**threshold**[`int`](https://docs.python.org/3/builtins/functions.html#int)

A flood starts when the number of annunciations in the trailing `window` reaches `threshold` (10 per 10 minutes).

**end_threshold**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

The flood ends when the trailing count falls below this value (default `threshold//2`).

**resolution**time-like

Grid on which the trailing count is evaluated.

Returns:

[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

`start` (first alarm of the flood), `end`, `n_alarms`, `n_unique`, `peak` (maximum trailing count), `first_alarm`.
