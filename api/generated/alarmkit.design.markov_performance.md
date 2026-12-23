> FAR, MAR and EDD of an alarm with deadband and delay-timers (Markov chain). The samples are assumed independent.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.markov_performance.html

# alarmkit.design.markov_performance

alarmkit.design.markov_performance(*p_set_normal*, *p_reset_normal*, *p_set_abnormal*, *p_reset_abnormal*, *on_delay=1*, *off_delay=1*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#markov_performance)

FAR, MAR and EDD of an alarm with deadband and delay-timers (Markov chain).

The samples are assumed independent. `p_set` is the probability that a sample is beyond the limit, `p_reset` that it is inside the deadband-shifted limit, in normal and abnormal operation.

Returns:

[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`far` (stationary probability of the alarm state in normal operation), `mar` (of the no-alarm state in abnormal operation) and `edd` (expected number of samples from the onset of the abnormality to the alarm, starting from the no-alarm state).

```
>>> :obj:`r` = :obj:`markov_performance`\(0.05, 0.95, 0.9, 0.1, on_delay=1, off_delay=1)
    ..

```

```
>>> :obj:`round`\(:obj:`r`\["far"], 3), :obj:`round`\(:obj:`r`\["edd"], 3)
    ..

```

(0.05, 1.111)
