> Classify a flood while it is still developing. Wraps a fitted-on-full-floods classifier and applies it to the prefix of a flood seen up to a time (expanding windows, as in early time-series classification).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.EarlyFloodClassifier.html

# alarmkit.floods.EarlyFloodClassifier

classalarmkit.floods.EarlyFloodClassifier(*classifier=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/floods.html#EarlyFloodClassifier)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Classify a flood while it is still developing.

Wraps a fitted-on-full-floods classifier and applies it to the prefix of a flood seen up to a time (expanding windows, as in early time-series classification).

Parameters:

**classifier**`estimator`

Any classifier that accepts episodes (default [`FloodClassifier`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.FloodClassifier.html#alarmkit.floods.FloodClassifier)).

accuracy_curve(*X*, *y*, *seconds=None*, *n_alarms=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/floods.html#EarlyFloodClassifier.accuracy_curve)

Accuracy as a function of the observed time (or number of alarms).
