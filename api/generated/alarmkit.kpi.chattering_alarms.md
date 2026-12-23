> Alarms whose chatter index exceeds cutoff (default 3 alarms/min). Also reports the ISA-18.2 count: the number of one-minute windows with three or more activations of the alarm.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.chattering_alarms.html

# alarmkit.kpi.chattering_alarms

alarmkit.kpi.chattering_alarms(*log*, *cutoff=0.05*, *tau=None*, *min_count=10*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/kpi.html#chattering_alarms)

Alarms whose chatter index exceeds `cutoff` (default 3 alarms/min).

Also reports the ISA-18.2 count: the number of one-minute windows with three or more activations of the alarm.

## Examples using `alarmkit.kpi.chattering_alarms`

!

[Chattering alarms: the chatter index and run-length based cleaning](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_01_chatter_index.html)

Chattering alarms: the chatter index and run-length based cleaning
