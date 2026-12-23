> Grid search of limit, deadband and delay-timers. The cost is w_far * FAR + w_mar * MAR + w_edd * EDD (weights); optional constraints on FAR and EDD. Returns all evaluated configurations sorted by cost (best first).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.design_alarm.html

# alarmkit.design.design_alarm

alarmkit.design.design_alarm(*normal*, *abnormal*, ***, *high=True*, *limits=None*, *deadbands=(0.0,)*, *on_delays=(1,)*, *off_delays=(1,)*, *weights=(1.0,1.0,0.0)*, *max_far=None*, *max_edd=None*, *method='markov'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#design_alarm)

Grid search of limit, deadband and delay-timers.

The cost is `w_far*FAR+w_mar*MAR+w_edd*EDD` (`weights`); optional constraints on FAR and EDD. Returns all evaluated configurations sorted by cost (best first).

## Examples using `alarmkit.design.design_alarm`

!

[Where to put a limit: false alarms, missed alarms and detection delay](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_01_far_mar.html)

Where to put a limit: false alarms, missed alarms and detection delay
