> The standard task suite of alarmkit on one dataset. data is an AlarmLog or a simulation result. The log is split in time (first split share for training).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.benchmark.html

# alarmkit.mlops.benchmark

alarmkit.mlops.benchmark(*data*, ***, *label='fault_id'*, *split=0.5*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/mlops.html#benchmark)

The standard task suite of alarmkit on one dataset.

`data` is an `AlarmLog` or a simulation result. The log is split in time (first `split` share for training). Tasks: load KPIs, chatter reduction, suppression (rules learned on the training part applied to the test part), next-alarm prediction (top-1/top-3, Markov and progression models), fault isolation from traces (when `label` exists) and flood classification.

Returns:

`DataFrame``with``task`, `method`, `metric`, `value`.

## Examples using `alarmkit.mlops.benchmark`

!

[How good is a method, and how sure are we? A benchmark and model cards](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_03_benchmark.html)

How good is a method, and how sure are we? A benchmark and model cards
