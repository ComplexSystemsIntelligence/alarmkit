> One-hot encoding of the first k distinct states (first-out alarms) of each episode.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.FirstAlarmsEncoder.html

# alarmkit.preprocessing.FirstAlarmsEncoder

classalarmkit.preprocessing.FirstAlarmsEncoder(*k=3*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/preprocessing.html#FirstAlarmsEncoder)

Bases: [`TransformerMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.TransformerMixin.html#sklearn.base.TransformerMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

One-hot encoding of the first `k` distinct states (first-out alarms) of each episode.
