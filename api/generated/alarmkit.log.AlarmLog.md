> An alarm and event (A&E) log. One row per annunciation. Names of the columns of data that hold the canonical fields, when they differ from the canonical names. alarm (the state id) is built as tag + "." + condition when missing;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.AlarmLog.html

# alarmkit.log.AlarmLog

classalarmkit.log.AlarmLog(*data*, ***, *alarm=None*, *tag=None*, *condition=None*, *start=None*, *end=None*, *priority=None*, *kind=None*, *sort=True*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

An alarm and event (A&E) log.

Parameters:

**data**[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) or [`AlarmLog`]

One row per annunciation.

**alarm, tag, condition, start, end, priority, kind**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Names of the columns of `data` that hold the canonical fields, when they differ from the canonical names. `alarm` (the state id) is built as `tag+"."+condition` when missing; `tag` is the part of the alarm id before the last dot when missing. `start` is required; numbers are read as seconds.

**sort**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Sort the events by activation time.

Notes

Canonical columns: `alarm`, `tag`, `condition`, `start`, `end`, `priority`, `kind` (`"alarm"`, `"warning"`, `"action"`, `"event"`). Any other column (`ack`, `unit`, `console`, `trace`, `fault`, …) is kept. Objects are immutable: every method returns a new log.

Examples

```
>>> import pandas as pd
>>> df = pd.DataFrame({"tag": ["TI1", "PI2", "TI1"], "condition": ["HI", "LO", "HI"],
...                    "start": [0, 30, 400], "end": [20, 90, 410]})
>>> log = AlarmLog(df)
>>> len(log), log.alarms
(3, ['PI2.LO', 'TI1.HI'])
>>> log.durations().tolist()
[20.0, 60.0, 10.0]

```

actions()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.actions)

Operator actions.

active_count(*freq='10min'*, *default_duration=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.active_count)

Number of simultaneously active (standing) alarms in each bin.

propertyalarms

Sorted list of the distinct states (alarm ids).

alarms_only()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.alarms_only)

Alarms and warnings (no operator actions and system events).

assign(***columns*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.assign)

Return a log with new or replaced columns (values or callables of the frame).

concat(**others*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.concat)

Concatenate logs and sort by activation time.

counts(*freq='10min'*, *by=None*, *start=None*, *end=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.counts)

Number of activations per time bin (`by=None`) or per bin and column value.

```
>>> import pandas as pd
>>> log = AlarmLog(pd.DataFrame({"alarm": ["a", "b", "a"], "start": [0, 30, 700]}))
>>> log.counts("10min").tolist()
[2, 1]

```

propertydf

A copy of the event table.

drop(*rows*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.drop)

Drop rows given by a boolean mask or integer positions.

durations()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.durations)

Duration of each annunciation in seconds (NaN if the end is unknown).

episodes(*by='trace'*, *min_events=1*, *label=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.episodes)

Group the events into episodes by a column (e.g. `"trace"`, `"fault_id"`, `"flood"`).

filter(***, *kind=None*, *alarms=None*, *tags=None*, *start=None*, *end=None*, *mask=None*, *exclude_alarms=None*, ***equals*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.filter)

Select events.

Parameters:

**kind**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str) or [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Keep these kinds (`"alarm"`, `"warning"`, `"action"`, `"event"`).

**alarms, tags**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list), `optional`

Keep these states or tags.

**exclude_alarms**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list), `optional`

Drop these states.

**start, end**time-like, `optional`

Keep events activated in `[start,end)`.

**mask**[`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)`of`[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values), `optional`

Row mask.

****equals**

`column=value` (or a list of values) conditions.

classmethodfrom_sequences(*sequences*, ***, *step='1s'*, *gap='1h'*, *start='2020-01-01'*, *labels=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.from_sequences)

Lay out token sequences on a time axis (one event per `step`, traces `gap` apart).

classmethodfrom_timeseries(*X*, *limits*, ***, *deadband=0.0*, *on_delay=1*, *off_delay=1*, *index=None*, *priority=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.from_timeseries)

Generate annunciations from process data with limit checking.

Parameters:

**X**[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame) or [`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)`of``shape` (`n`, `m`)

Process data. A DataFrame with a DatetimeIndex gives the times; otherwise `index` (or sample numbers as seconds) is used.

**limits**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict) or `MasterAlarmDatabase`

`{column:{"HI":value,"LO":value,"HH":...,"LL":...}}`.

**deadband**[`float`](https://docs.python.org/3/builtins/functions.html#float) or [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Hysteresis: an alarm on a high limit clears when the value falls below `limit-deadband` (above `limit+deadband` for low limits). A dict gives it per column.

**on_delay, off_delay**[`int`](https://docs.python.org/3/builtins/functions.html#int) or [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Number of consecutive samples beyond (inside) the limit needed to raise (clear) the alarm: the delay-timers of ISA-18.2.

**priority**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict), `optional`

`{condition:priority}`, e.g. `{"HH":1,"HI":2}`.

classmethodfrom_transitions(*data*, ***, *time='time'*, *alarm='alarm'*, *event='event'*, *activate=('ALM','ALARM','ACT','ON')*, *clear=('RTN','NORMAL','CLR','OFF')*, *acknowledge=('ACK',)*, *action=('OPR','ACTION','OPERATOR')*, *keep=()*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.from_transitions)

Build intervals from a DCS export with one row per transition.

Activation rows open an annunciation, return-to-normal rows close the last open annunciation of the same alarm, acknowledgement rows set the `ack` time and action rows become `kind="action"` events.

```
>>> import pandas as pd
>>> tr = pd.DataFrame({"time": [0, 5, 20, 30], "alarm": ["T.HI", "T.HI", "T.HI", "V1"],
...                    "event": ["ALM", "ACK", "RTN", "OPR"]})
>>> AlarmLog.from_transitions(tr).to_frame()[["alarm", "kind"]].values.tolist()
[['T.HI', 'alarm'], ['V1', 'action']]

```

relabel(*mapping*, *column='alarm'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.relabel)

Rename states (or the values of another column) with a dict or a function.

roll_up(*hierarchy*, *level*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.roll_up)

Replace each state with its ancestor at a hierarchy level (see `PlantHierarchy`).

segment(*gap='60s'*, *use_end=True*, *min_events=1*, *normal_start=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.segment)

Split the log into traces separated by quiet periods (thesis, ch. 5).

A new trace starts when an activation comes more than `gap` after every earlier event has started (and, with `use_end`, returned to normal).

Parameters:

**gap**time-like

Length of the quiet period that separates traces.

**use_end**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Measure the quiet period from the latest return to normal.

**min_events**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Drop traces with fewer events.

**normal_start**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Prepend a pseudo-state (e.g. `"NORMAL"`) to every trace, so that mined sequences can start from normal operation.

sequence()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.sequence)

The whole log as one sequence of states.

propertyspan

Time covered by the log.

summary()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.summary)

Per-state summary: count, mean/median duration, first and last activation.

propertytags

Sorted list of the distinct tags.

to_binary(*freq='1min'*, *mode='active'*, *alarms=None*, *start=None*, *end=None*, *default_duration=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.to_binary)

Binary time × state matrix $\mathbf{B}$.

Parameters:

**freq**time-like

Bin width.

**mode**{“active”, “activation”}

`"active"`: 1 while the alarm is active (needs end times, otherwise `default_duration` or one bin is used); `"activation"`: 1 in the bin of each activation.

**alarms**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list), `optional`

Columns (states) in this order; default all states.

to_frame()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#AlarmLog.to_frame)

The event table as a DataFrame (copy).
