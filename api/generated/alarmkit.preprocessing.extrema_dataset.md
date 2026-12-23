> Training set of the “max–min” alarm design (thesis, ch. 3). Every contiguous period with the same non-normal label (a fault occurrence) gives one sample: the maxima and minima of the variables from its start over horizon samples…

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.extrema_dataset.html

# alarmkit.preprocessing.extrema_dataset

alarmkit.preprocessing.extrema_dataset(*X*, *labels*, ***, *horizon=None*, *normal_label=0*, *normal_window=120*, *normal_samples=None*, *random_state=0*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/preprocessing.html#extrema_dataset)

Training set of the “max–min” alarm design (thesis, ch. 3).

Every contiguous period with the same non-normal label (a fault occurrence) gives one sample: the maxima and minima of the variables from its start over `horizon` samples (default: the whole period). Normal operation gives samples of windows of `normal_window` samples.

Returns:

**S**`DataFrame`

Columns `max(x)` and `min(x)` for every variable.

**y**[`ndarray`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray)

The label of each sample.

## Examples using `alarmkit.preprocessing.extrema_dataset`

!

[Limits that identify faults: alarm design with a decision tree](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_02_decision_tree_limits.html)

Limits that identify faults: alarm design with a decision tree
