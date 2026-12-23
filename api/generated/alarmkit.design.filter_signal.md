> Causal filter of a process signal before the alarm limit is applied. Filtering reduces the overlap of the normal and abnormal distributions and with it both the false and the missed alarm rates, at the price of a detection delay…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.filter_signal.html

# alarmkit.design.filter_signal

alarmkit.design.filter_signal(*x*, *kind='ma'*, *n=5*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#filter_signal)

Causal filter of a process signal before the alarm limit is applied.

Filtering reduces the overlap of the normal and abnormal distributions and with it both the false and the missed alarm rates, at the price of a detection delay, like a delay-timer but acting on the signal (Izadi et al., 2009). `kind`: `"ma"` (moving average of `n` samples), `"ewma"` (exponentially weighted, $\lambda=2/(n+1)$) or `"median"`.

```
>>> filter_signal([0, 0, 3, 0, 0], "median", 3).tolist()
[0.0, 0.0, 0.0, 0.0, 0.0]

```

## Examples using `alarmkit.design.filter_signal`

!

[Where to put a limit: false alarms, missed alarms and detection delay](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_01_far_mar.html)

Where to put a limit: false alarms, missed alarms and detection delay
