> Hierarchical clustering of floods on alignment similarity. Similarity measure (see similarity_matrix()). Number of clusters; otherwise distance_threshold cuts the tree.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.FloodClusterer.html

# alarmkit.floods.FloodClusterer

classalarmkit.floods.FloodClusterer(*method='sw'*, *n_clusters=None*, *distance_threshold=0.6*, *linkage='average'*, *time_scale=300.0*, *max_len=60*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/floods.html#FloodClusterer)

Bases: [`ClusterMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.ClusterMixin.html#sklearn.base.ClusterMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Hierarchical clustering of floods on alignment similarity.

Parameters:

**method**{“sw”, “tsw”, “jaccard”}

Similarity measure (see [`similarity_matrix()`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.similarity_matrix.html#alarmkit.floods.similarity_matrix)).

**n_clusters**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Number of clusters; otherwise `distance_threshold` cuts the tree.

**distance_threshold**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Cut height on the distance $1-\text{similarity}$.

**linkage**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Linkage of [`scipy.cluster.hierarchy.linkage()`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.hierarchy.linkage.html#scipy.cluster.hierarchy.linkage).

Attributes:

**labels_**[`ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

**similarity_**[`ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

**linkage_**[`ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

**patterns_**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Consensus pattern of each cluster.
