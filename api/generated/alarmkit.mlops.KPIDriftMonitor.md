> Detect a lasting change in alarm KPIs with the Page–Hinkley test. Tolerated change, in units of the baseline standard deviation. Alarm threshold of the cumulative statistic (same units).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.KPIDriftMonitor.html

# alarmkit.mlops.KPIDriftMonitor

classalarmkit.mlops.KPIDriftMonitor(*delta=0.5*, *threshold=5.0*, *direction='up'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/mlops.html#KPIDriftMonitor)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Detect a lasting change in alarm KPIs with the Page–Hinkley test.

Parameters:

**delta**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Tolerated change, in units of the baseline standard deviation.

**threshold**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Alarm threshold of the cumulative statistic (same units).

**direction**{“up”, “down”, “both”}

Examples

```
>>> import pandas as pd
>>> s = pd.Series([10, 11, 9, 10, 10, 11, 10, 9, 30, 31, 29, 32])
>>> KPIDriftMonitor(threshold=5).fit(s[:8]).detect(s)["drift"].tolist()[7:9]
[False, True]

```
