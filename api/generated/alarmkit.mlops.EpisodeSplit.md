> Forward-chaining split of time-ordered episodes. Fold i trains on the first i blocks and tests on block i+1, so that a model is never tested on episodes older than its training data (the information of the future must not leak…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.mlops.EpisodeSplit.html

# alarmkit.mlops.EpisodeSplit

classalarmkit.mlops.EpisodeSplit(*n_splits=5*, *gap=0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/mlops.html#EpisodeSplit)

Bases: `BaseCrossValidator`

Forward-chaining split of time-ordered episodes.

Fold $i$ trains on the first $i$ blocks and tests on block $i+1$, so that a model is never tested on episodes older than its training data (the information of the future must not leak into the past).

get_n_splits(*X=None*, *y=None*, *groups=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/mlops.html#EpisodeSplit.get_n_splits)

Returns the number of splitting iterations in the cross-validator.

split(*X*, *y=None*, *groups=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/mlops.html#EpisodeSplit.split)

Generate indices to split data into training and test set.

Parameters:

**X**[array_like](https://numpy.org/doc/stable/glossary.html#term-array_like)`of``shape` (`n_samples`, `n_features`)

Training data, where n_samples is the number of samples and n_features is the number of features.

**y**[array_like](https://numpy.org/doc/stable/glossary.html#term-array_like)`of``shape` (n_samples,)

The target variable for supervised learning problems.

**groups**[array_like](https://numpy.org/doc/stable/glossary.html#term-array_like)`of``shape` (n_samples,), default=None

Group labels for the samples used while splitting the dataset into train/test set.

Yields:

**train**[`ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

The training set indices for that split.

**test**[`ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

The testing set indices for that split.

## Examples using `alarmkit.mlops.EpisodeSplit`

!

[From the log to a saved model: pipelines, honest validation, hand-over](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/10_operation/plot_04_pipeline.html)

From the log to a saved model: pipelines, honest validation, hand-over
