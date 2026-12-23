> Variable-order Markov model of alarm sequences. The probability of the next state given the last n states is the relative frequency observed in the training sequences;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.NextAlarmPredictor.html

# alarmkit.prediction.NextAlarmPredictor

classalarmkit.prediction.NextAlarmPredictor(*max_order=3*, *backoff=0.4*, *dedupe=False*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#NextAlarmPredictor)

Bases: `AccuracyScoreMixin`, [`ClassifierMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.ClassifierMixin.html#sklearn.base.ClassifierMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Variable-order Markov model of alarm sequences.

The probability of the next state given the last $n$ states is the relative frequency observed in the training sequences; contexts that were not seen back off to shorter ones (interpolated, with weight `backoff` per order), down to the unigram distribution.

Parameters:

**max_order**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Longest context.

**backoff**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Weight of the shorter context in the interpolation.

**dedupe**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Remove immediate repetitions (chattering) before learning.

Examples

```
>>> m = NextAlarmPredictor(max_order=2).fit([["a", "b", "c"]] * 5 + [["a", "b", "d"]])
>>> m.predict([["a", "b"]]).tolist()
['c']

```

fit(*X*, *y=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#NextAlarmPredictor.fit)

Fit on sequences (`y=None`) or on (prefix, next) pairs.

top(*prefix*, *k=3*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#NextAlarmPredictor.top)

The `k` most probable next states after `prefix`.
