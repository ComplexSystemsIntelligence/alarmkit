> Apply on- and off-delay timers to a recorded log (what-if analysis). An on-delay of T_on seconds suppresses annunciations shorter than T_on and delays the others;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.DelayTimerFilter.html

# alarmkit.preprocessing.DelayTimerFilter

classalarmkit.preprocessing.DelayTimerFilter(*on_delay=0.0*, *off_delay=0.0*, *alarms=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/preprocessing.html#DelayTimerFilter)

Bases: `_LogTransformer`

Apply on- and off-delay timers to a recorded log (what-if analysis).

An on-delay of $T_\text{on}$ seconds suppresses annunciations shorter than $T_\text{on}$ and delays the others; an off-delay of $T_\text{off}$ merges an annunciation with the next one of the same alarm when it returns within $T_\text{off}$. With both timers the off-delay can only hold an alarm that the on-delay has already raised, as in the control system: a train of pulses that are all shorter than $T_\text{on}$ never raises the alarm. The result estimates the log that the delay-timers would have produced, without process data.

The `end` of an annunciation is the end of its last signal; the alarm would stay on the operator’s list for $T_\text{off}$ longer.
