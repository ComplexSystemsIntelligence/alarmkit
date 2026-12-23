> Annunciations that on/off delay-timers would have removed from the recorded log. Returns one row per alarm and delay combination: remaining, reduction (share removed) and mean_added_delay_s (the on-delay, paid by every…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.rationalization.delay_what_if.html

# alarmkit.rationalization.delay_what_if

alarmkit.rationalization.delay_what_if(*log*, *alarms=None*, *on_delays=(0,5,10,30,60)*, *off_delays=(0,30,60,120)*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/rationalization.html#delay_what_if)

Annunciations that on/off delay-timers would have removed from the recorded log.

Returns one row per alarm and delay combination: `remaining`, `reduction` (share removed) and `mean_added_delay_s` (the on-delay, paid by every annunciation that remains).

## Examples using `alarmkit.rationalization.delay_what_if`

!

[Fleeting and standing alarms, and what delay-timers would have done](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_02_delays_and_durations.html)

Fleeting and standing alarms, and what delay-timers would have done
