> Recommend operator actions from the alarms of the recent past. For every recorded action the alarms annunciated in the preceding window form its context;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.operator.ActionRecommender.html

# alarmkit.operator.ActionRecommender

classalarmkit.operator.ActionRecommender(*window='15min'*, *alpha=0.5*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/operator.html#ActionRecommender)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Recommend operator actions from the alarms of the recent past.

For every recorded action the alarms annunciated in the preceding `window` form its context; a naive Bayes model over these contexts estimates $P(\text{action}\mid\text{recent alarms})$. Asked with the current alarms, it returns the actions that experienced operators took in similar situations, with the number of past cases behind each.

Parameters:

**window**time-like

**alpha**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Laplace smoothing.

fit(*X*, *y=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/operator.html#ActionRecommender.fit)

Fit on an `AlarmLog` with actions, or on (contexts, actions).

recommend(*recent_alarms*, *k=3*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/operator.html#ActionRecommender.recommend)

Top-`k` actions for the current alarms, with probability and number of past cases.
