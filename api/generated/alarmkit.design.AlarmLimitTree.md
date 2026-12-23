> Informative alarm limits from a decision tree (thesis, ch. 3). The tree is trained to separate normal operation from the faults. Each split x_k <= kappa becomes an alarm limit on x_k;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.AlarmLimitTree.html

# alarmkit.design.AlarmLimitTree

classalarmkit.design.AlarmLimitTree(*max_depth=5*, *min_samples_leaf=1*, *max_leaf_nodes=None*, *criterion='gini'*, *class_weight=None*, *normal_label=0*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#AlarmLimitTree)

Bases: [`ClassifierMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.ClassifierMixin.html#sklearn.base.ClassifierMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Informative alarm limits from a decision tree (thesis, ch. 3).

The tree is trained to separate normal operation from the faults. Each split `x_k<=kappa` becomes an alarm limit on `x_k`; the side of the split that holds fewer normal samples is the alarm side (`HI` when it is the `>kappa` side). The tree itself is the alarm-based fault identification rule: the co-occurrence of the alarms along a path points to the fault of the leaf. Features named `max(v)`/`min(v)` (from [`extrema_dataset()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.extrema_dataset.html#alarmkit.preprocessing.extrema_dataset) or [`MaxMinWindowFeatures`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.MaxMinWindowFeatures.html#alarmkit.preprocessing.MaxMinWindowFeatures)) give `HI`/`LO` limits on `v`.

Parameters:

**max_depth, min_samples_leaf, max_leaf_nodes, criterion, class_weight, random_state**

Passed to [`sklearn.tree.DecisionTreeClassifier`](https://scikit-learn.org/stable/modules/generated/sklearn.tree.DecisionTreeClassifier.html#sklearn.tree.DecisionTreeClassifier).

**normal_label**[`object`](https://docs.python.org/3/builtins/functions.html#object)

Label of normal operation.

Attributes:

**tree_**`DecisionTreeClassifier`

**alarm_limits_**`DataFrame`

`node`, `feature`, `variable`, `condition`, `limit`, `samples`, `normal_share_alarm_side`.

**n_alarms_**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Number of distinct alarms the tree needs.

Examples

```
>>> import numpy as np, pandas as pd
>>> rng = np.random.default_rng(0)
>>> X = pd.DataFrame({"T": np.r_[rng.normal(0, 1, 200), rng.normal(5, 1, 100)],
...                   "P": rng.normal(0, 1, 300)})
>>> y = np.r_[np.zeros(200, int), np.ones(100, int)]
>>> t = AlarmLimitTree(max_depth=1).fit(X, y)
>>> t.alarm_limits_[["variable", "condition"]].values.tolist()
[['T', 'HI']]

```

identify(*X_process*, *window*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#AlarmLimitTree.identify)

Online fault identification: the tree applied to sliding-window extrema.

For trees trained on `max(v)`/`min(v)` features; `window` is the length (samples) of the sliding window.

rules(*class_names=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#AlarmLimitTree.rules)

The tree as readable alarm rules.

to_mad(*priority=2*, *deadband=0.0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#AlarmLimitTree.to_mad)

The designed limits as a master alarm database (one alarm per variable, condition and limit).
