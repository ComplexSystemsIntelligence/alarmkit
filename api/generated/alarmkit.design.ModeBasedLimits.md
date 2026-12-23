> State-based (mode-dependent) alarm limits. Limits are placed at quantiles of normal data separately for every operating mode, so that a change of throughput does not raise alarms that are normal for the new mode (dynamic /…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.ModeBasedLimits.html

# alarmkit.design.ModeBasedLimits

classalarmkit.design.ModeBasedLimits(*quantile=0.999*, *margin=0.3*, *deadband_fraction=0.05*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#ModeBasedLimits)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

State-based (mode-dependent) alarm limits.

Limits are placed at quantiles of normal data separately for every operating mode, so that a change of throughput does not raise alarms that are normal for the new mode (dynamic / state-based alarming, Wang & Chen 2016; ISA-18.2 “designed suppression”).

Parameters:

**quantile**[`float`](https://docs.python.org/3/builtins/functions.html#float)

**margin**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Extra margin as a fraction of the per-mode range.

apply(*X*, *modes*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#ModeBasedLimits.apply)

Alarms raised with the limits of the current mode.
