> Groups of correlated alarms (hierarchical clustering of the similarity matrix). Similarity measure (SIMILARITY_MEASURES). Alarms are grouped while their (average-linkage) similarity exceeds it.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.AlarmClusterer.html

# alarmkit.correlation.AlarmClusterer

classalarmkit.correlation.AlarmClusterer(*method='jaccard'*, *threshold=0.5*, *freq='1min'*, *mode='active'*, *dilate=1*, *min_count=3*, *linkage='average'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/correlation.html#AlarmClusterer)

Bases: [`ClusterMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.ClusterMixin.html#sklearn.base.ClusterMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Groups of correlated alarms (hierarchical clustering of the similarity matrix).

Parameters:

**method**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Similarity measure ([`SIMILARITY_MEASURES`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.SIMILARITY_MEASURES.html#alarmkit.correlation.SIMILARITY_MEASURES)).

**threshold**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Alarms are grouped while their (average-linkage) similarity exceeds it.

**freq, mode, dilate, min_count**`see`[`alarm_similarity()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.correlation.alarm_similarity.html#alarmkit.correlation.alarm_similarity).

Attributes:

**similarity_**`DataFrame`

**labels_**[`ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

Group of each alarm in `similarity_.index` order.

**groups_**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)

Groups with at least two alarms, largest first.
