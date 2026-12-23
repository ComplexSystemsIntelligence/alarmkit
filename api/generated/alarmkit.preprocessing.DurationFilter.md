> Drop fleeting and long-standing annunciations (thesis, ch. 5). Seconds; shorter annunciations are dropped (default 10 s: an alarm that clears before the operator can react is not informative).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.DurationFilter.html

# alarmkit.preprocessing.DurationFilter

classalarmkit.preprocessing.DurationFilter(*min_duration=10.0*, *max_duration='2h'*, *keep_unknown=True*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/preprocessing.html#DurationFilter)

Bases: `_LogTransformer`

Drop fleeting and long-standing annunciations (thesis, ch. 5).

Parameters:

**min_duration**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Seconds; shorter annunciations are dropped (default 10 s: an alarm that clears before the operator can react is not informative).

**max_duration**time-like, `optional`

Longer annunciations are dropped (default 2 h: standing alarms that the operators ignore or shelve).

**keep_unknown**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Keep annunciations without an end time.
