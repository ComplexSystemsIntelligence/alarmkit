> PCA-based multivariate alarm on Hotelling’s T^2 and the Q (SPE) statistic. Fitted on normal operation;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.PCAAlarm.html

# alarmkit.design.PCAAlarm

classalarmkit.design.PCAAlarm(*n_components=0.9*, *alpha=0.99*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#PCAAlarm)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

PCA-based multivariate alarm on Hotelling’s $T^2$ and the $Q$ (SPE) statistic.

Fitted on normal operation; `predict` returns 1 where either statistic exceeds its control limit (Kondaveeti, Shah & Izadi, 2009 use these statistics to generate fewer, more informative alarms).

Parameters:

**n_components**[`int`](https://docs.python.org/3/builtins/functions.html#int) or [`float`](https://docs.python.org/3/builtins/functions.html#float)

Number of components, or explained-variance fraction.

**alpha**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Confidence level of the control limits.

contributions(*X*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#PCAAlarm.contributions)

Squared residual contribution of each variable to $Q$.

to_log(*X*, *name='PCA'*, *on_delay=1*, *off_delay=1*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#PCAAlarm.to_log)

Annunciations of the T²/Q alarms (with delay-timers) as an `AlarmLog`.
