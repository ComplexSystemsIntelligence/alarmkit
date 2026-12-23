> Rationalised alarm definitions (the alarm philosophy in table form). One row per alarm with at least tag, condition and limit.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.config.MasterAlarmDatabase.html

# alarmkit.config.MasterAlarmDatabase

classalarmkit.config.MasterAlarmDatabase(*data*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#MasterAlarmDatabase)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Rationalised alarm definitions (the alarm philosophy in table form).

Parameters:

**data**[`pandas.DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)

One row per alarm with at least `tag`, `condition` and `limit`. Optional columns: `deadband` (engineering units), `on_delay` and `off_delay` (samples), `priority`, `consequence`, `corrective_action`, `response_time` (s), `severity`, `unit`.

Examples

```
>>> mad = MasterAlarmDatabase.from_limits({"T": {"HI": 80, "HH": 95}}, deadband=2)
>>> mad.to_frame()[["alarm", "limit", "deadband"]].values.tolist()
[['T.HI', 80.0, 2.0], ['T.HH', 95.0, 2.0]]

```

apply(*X*, *index=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#MasterAlarmDatabase.apply)

Generate the alarm log that this configuration raises on process data `X`.

audit(*running*, *attributes=('limit','deadband','on_delay','off_delay','priority')*, *rtol=1e-09*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#MasterAlarmDatabase.audit)

Compare the running (DCS) configuration with the master database.

Returns one row per deviating attribute: `alarm`, `attribute`, `master`, `running`. Alarms missing from either side are reported with attribute `"<missing>"`. The daily count of deviations is the enforcement metric of the thesis (ch. 2, Fig. 2.16).

classmethodfrom_limits(*limits*, ***, *deadband=0.0*, *on_delay=1*, *off_delay=1*, *priority=None*, ***attributes*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#MasterAlarmDatabase.from_limits)

Build from `{tag:{"HI":value,"LO":value,...}}`.

classmethodfrom_normal_operation(*X*, ***, *quantile=0.995*, *margin=0.0*, *conditions=('LO','HI')*, *deadband_fraction=0.0*, *columns=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#MasterAlarmDatabase.from_normal_operation)

Place limits at quantiles of normal-operation data (the simple practice of the thesis, ch. 4: the extrema of fault-free simulations become limits).

Parameters:

**X**`DataFrame`

Normal-operation data.

**quantile**[`float`](https://docs.python.org/3/builtins/functions.html#float)

`HI` at the `quantile`, `LO` at `1-quantile`.

**margin**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Extra margin as a fraction of the observed range.

**deadband_fraction**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Deadband as a fraction of the observed range.

limits()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#MasterAlarmDatabase.limits)

`{tag:{condition:limit}}`.

update(*alarm*, ***values*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/config.html#MasterAlarmDatabase.update)

Return a copy with changed attributes of one alarm.
