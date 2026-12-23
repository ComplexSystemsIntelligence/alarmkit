> Nearest-neighbour flood classifier with an “unknown” option (open-set). A new flood gets the label of the most similar historical floods.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.FloodClassifier.html

# alarmkit.floods.FloodClassifier

classalarmkit.floods.FloodClassifier(*method='sw'*, *n_neighbors=3*, *unknown_threshold=None*, *time_scale=300.0*, *max_len=60*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/floods.html#FloodClassifier)

Bases: `AccuracyScoreMixin`, [`ClassifierMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.ClassifierMixin.html#sklearn.base.ClassifierMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Nearest-neighbour flood classifier with an “unknown” option (open-set).

A new flood gets the label of the most similar historical floods. When the best similarity is below `unknown_threshold` the flood is reported as `"unknown"`, so that a new situation is not forced into a known class (the open-set problem of Manca & Fay, 2024).

Parameters:

**method**{“sw”, “tsw”, “jaccard”}

**n_neighbors**[`int`](https://docs.python.org/3/builtins/functions.html#int)

**unknown_threshold**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

**time_scale, max_len**`see`[`similarity_matrix()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.similarity_matrix.html#alarmkit.floods.similarity_matrix)

Examples

```
>>> from alarmkit.datasets import make_alarm_sequences
>>> es = make_alarm_sequences(n_per_class=20, random_state=1)
>>> clf = FloodClassifier().fit(es[:80], es.labels[:80])
>>> clf.score(es[80:], es.labels[80:]) > 0.8
True

```

kneighbors(*X*, *n_neighbors=3*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/floods.html#FloodClassifier.kneighbors)

Indices and similarities of the most similar historical floods.
