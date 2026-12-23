> Rolling maxima and minima of process variables (thesis, ch. 3). The decision tree that places informative alarm limits is trained on the extrema of the variables after the faults;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.MaxMinWindowFeatures.html

# alarmkit.preprocessing.MaxMinWindowFeatures

classalarmkit.preprocessing.MaxMinWindowFeatures(*window=60*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/preprocessing.html#MaxMinWindowFeatures)

Bases: [`TransformerMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.TransformerMixin.html#sklearn.base.TransformerMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Rolling maxima and minima of process variables (thesis, ch. 3).

The decision tree that places informative alarm limits is trained on the extrema of the variables after the faults; online, the extrema over a sliding window of the same length feed the tree. `transform` returns `[max(x_1..x_m),min(x_1..x_m)]` over the trailing `window` samples.
