> Trailing-window statistics of process variables (mean, std, min, max, slope, last).

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.preprocessing.RollingFeatures.html

# alarmkit.preprocessing.RollingFeatures

classalarmkit.preprocessing.RollingFeatures(*window=60*, *stats=('last','mean','std','min','max','slope')*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/preprocessing.html#RollingFeatures)

Bases: [`TransformerMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.TransformerMixin.html#sklearn.base.TransformerMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Trailing-window statistics of process variables (mean, std, min, max, slope, last).
