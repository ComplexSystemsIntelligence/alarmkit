> Delays between the activations of source and the next activation of target. The distribution of these delays shows how fast a malfunction spreads from one alarm to the other (thesis ch. 4.3.5);

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.transition_times.html

# alarmkit.patterns.transition_times

alarmkit.patterns.transition_times(*log*, *source*, *target*, *window='30min'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#transition_times)

Delays between the activations of `source` and the next activation of `target`.

The distribution of these delays shows how fast a malfunction spreads from one alarm to the other (thesis ch. 4.3.5); it is typically right-skewed, close to lognormal, and its upper quantiles are natural time-outs of a suppression rule `source→target`. `attrs` holds the parameters `mu` and `sigma` of the lognormal fit and the share `followed` of the source activations that were followed by the target within the window.

## Examples using `alarmkit.patterns.transition_times`

!

[Which alarms can be predicted, and safely suppressed?](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_03_suppression_rules.html)

Which alarms can be predicted, and safely suppressed?
