> Counts (or presence) of states in each episode — the “fingerprint” of a fault. Presence instead of counts. Use only the first k events of each episode (early diagnosis).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.BagOfAlarms.html

# alarmkit.preprocessing.BagOfAlarms

classalarmkit.preprocessing.BagOfAlarms(*binary=False*, *first_k=None*, *normalize=False*, *min_count=1*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/preprocessing.html#BagOfAlarms)

Bases: [`TransformerMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.TransformerMixin.html#sklearn.base.TransformerMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Counts (or presence) of states in each episode — the “fingerprint” of a fault.

Parameters:

**binary**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Presence instead of counts.

**first_k**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Use only the first `k` events of each episode (early diagnosis).

**normalize**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Divide each row by its sum.

**min_count**[`int`](https://docs.python.org/3/builtins/functions.html#int)

States occurring in fewer episodes are dropped.

Examples

```
>>> BagOfAlarms(binary=True).fit_transform([["a", "b", "a"], ["b", "c"]]).tolist()
[[1, 1, 0], [0, 1, 1]]

```
