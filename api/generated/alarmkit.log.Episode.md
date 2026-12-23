> A trace or an alarm flood: states with activation (and end) times. Optional class (fault, flood type). Activation times in seconds from the first activation.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.Episode.html

# alarmkit.log.Episode

classalarmkit.log.Episode(*states*, *times*, *ends=None*, *label=None*, *meta=<factory>*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#Episode)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A trace or an alarm flood: states with activation (and end) times.

Attributes:

**states**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

**times**[`pandas.DatetimeIndex`](https://pandas.pydata.org/docs/reference/api/pandas.DatetimeIndex.html#pandas.DatetimeIndex)

**ends**[`pandas.DatetimeIndex`](https://pandas.pydata.org/docs/reference/api/pandas.DatetimeIndex.html#pandas.DatetimeIndex)

**label**[`object`](https://docs.python.org/3/builtins/functions.html#object)

Optional class (fault, flood type).

**meta**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

head(*k*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#Episode.head)

The first `k` events.

offsets()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#Episode.offsets)

Activation times in seconds from the first activation.

unique()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#Episode.unique)

Keep the first activation of each state (removes repeats and chattering).

until(*seconds*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#Episode.until)

The events activated within `seconds` from the start.
