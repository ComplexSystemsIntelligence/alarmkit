> Probability that an alarm will be raised within a horizon, from process data. The target at time t is 1 if one of alarms activates in (t, t+h]; the features are trailing-window statistics of the process variables;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.AlarmForecaster.html

# alarmkit.prediction.AlarmForecaster

classalarmkit.prediction.AlarmForecaster(*alarms=None*, *horizon='10min'*, *window=60*, *estimator=None*, *step=6*, *exclude_active=True*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#AlarmForecaster)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Probability that an alarm will be raised within a horizon, from process data.

The target at time $t$ is 1 if one of `alarms` activates in $(t, t+h]$; the features are trailing-window statistics of the process variables; any probabilistic scikit-learn classifier learns the mapping (default: gradient boosting). A high predicted risk before the alarm gives the operator time to act — or shows that the alarm limit could be moved to an earlier, more informative point.

Parameters:

**alarms**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

**horizon**time-like

**window**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Samples of the trailing feature window.

**estimator**`classifier`, `optional`

**step**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Use every `step`-th sample for training (subsampling).

evaluate(*X*, *log*, *threshold=0.5*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#AlarmForecaster.evaluate)

ROC AUC, precision/recall at `threshold` and the median warning time before the alarms.

targets(*X*, *log*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#AlarmForecaster.targets)

Target (alarm within the horizon) and mask of samples where no target alarm is active.
