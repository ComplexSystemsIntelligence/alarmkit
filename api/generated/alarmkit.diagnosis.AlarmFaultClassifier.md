> Fault isolation from alarm episodes with any scikit-learn classifier. Bag of alarms (presence), n-grams of consecutive alarms, or the first k distinct alarms.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.diagnosis.AlarmFaultClassifier.html

# alarmkit.diagnosis.AlarmFaultClassifier

classalarmkit.diagnosis.AlarmFaultClassifier(*representation='bag'*, *first_k=None*, *estimator=None*, *k=3*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/diagnosis.html#AlarmFaultClassifier)

Bases: `AccuracyScoreMixin`, [`ClassifierMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.ClassifierMixin.html#sklearn.base.ClassifierMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Fault isolation from alarm episodes with any scikit-learn classifier.

Parameters:

**representation**{“bag”, “ngram”, “first”}

Bag of alarms (presence), n-grams of consecutive alarms, or the first `k` distinct alarms.

**first_k**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Use only the first `k` events of each episode (early isolation).

**estimator**`classifier`, `optional`

Default: random forest with 300 trees.

Examples

```
>>> from alarmkit.datasets import make_alarm_sequences
>>> es = make_alarm_sequences(n_per_class=30, random_state=0)
>>> clf = AlarmFaultClassifier().fit(es[:100], es.labels[:100])
>>> clf.score(es[100:], es.labels[100:]) > 0.8
True

```

feature_importance()[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/diagnosis.html#AlarmFaultClassifier.feature_importance)

Importance of the features (alarms or n-grams) for tree-based estimators.
