> FAR, MAR and EDD of one alarm configuration from recorded data. method="markov" estimates the per-sample probabilities from the data and uses markov_performance();

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.evaluate_alarm.html

# alarmkit.design.evaluate_alarm

alarmkit.design.evaluate_alarm(*normal*, *abnormal*, *limit*, ***, *high=True*, *deadband=0.0*, *on_delay=1*, *off_delay=1*, *method='markov'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#evaluate_alarm)

FAR, MAR and EDD of one alarm configuration from recorded data.

`method="markov"` estimates the per-sample probabilities from the data and uses [`markov_performance()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.markov_performance.html#alarmkit.design.markov_performance); `method="empirical"` runs the alarm logic on the recorded sequences (`abnormal` may be a list of abnormal episodes; the delay is measured from each episode start).
