> Convert a window specification to a pandas.Timedelta. Integers and floats are seconds; strings use the pandas syntax ("10min", "60s", "2h").

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.log.to_timedelta.html

# alarmkit.log.to_timedelta

alarmkit.log.to_timedelta(*value*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/log.html#to_timedelta)

Convert a window specification to a [`pandas.Timedelta`](https://pandas.pydata.org/docs/reference/api/pandas.Timedelta.html#pandas.Timedelta).

Integers and floats are seconds; strings use the pandas syntax (`"10min"`, `"60s"`, `"2h"`).

```
>>> to_timedelta(90), to_timedelta("10min")
(Timedelta('0 days 00:01:30'), Timedelta('0 days 00:10:00'))

```
