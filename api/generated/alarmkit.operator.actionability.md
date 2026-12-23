> Share of alarms followed by an operator action within window (thesis ch. 2.3.8). overall share and per_alarm (DataFrame: alarm, count, actioned, share). The value compares the same plant before and after a change;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.actionability.html

# alarmkit.operator.actionability

alarmkit.operator.actionability(*log*, *window='60s'*, *same_console=False*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/operator.html#actionability)

Share of alarms followed by an operator action within `window` (thesis ch. 2.3.8).

Returns:

[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`overall` share and `per_alarm` (DataFrame: alarm, count, actioned, share). The value compares the same plant before and after a change; it is not a cross-plant benchmark because actions outside the control system are not logged.

```
>>> :obj:`import` :obj:`pandas` :obj:`as` :obj:`pd`
    ..

```

```
>>> :obj:`log` = :obj:`AlarmLog`\(:obj:`pd.DataFrame`\({"alarm": ["T.HI", "OP1", "P.LO"], "start": [0, 30, 500],
    ..

```

… “kind”: [“alarm”, “action”, “alarm”]}))

```
>>> :obj:`actionability`\(:obj:`log`)["overall"]
    ..

```

0.5
