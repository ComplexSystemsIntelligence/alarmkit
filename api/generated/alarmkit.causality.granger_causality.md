> Does the past of x improve the linear prediction of y ? (Granger causality.) Two autoregressive models of y are fitted by least squares, one with order lags of y only and one with the lags of x added;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.granger_causality.html

# alarmkit.causality.granger_causality

alarmkit.causality.granger_causality(*x*, *y*, *order=2*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/causality.html#granger_causality)

Does the past of `x` improve the linear prediction of `y`? (Granger causality.)

Two autoregressive models of `y` are fitted by least squares, one with `order` lags of `y` only and one with the lags of `x` added; the F-test of the reduction of the residual sum of squares gives the statistic and its p-value. On process measurements it is the classical linear counterpart of transfer entropy for finding the direction in which a disturbance propagates (Yang et al., 2014).

Returns `(F,p_value)`.

```
>>> import numpy as np
>>> rng = np.random.default_rng(0)
>>> x = rng.normal(size=500)
>>> y = np.r_[0, 0.8 * x[:-1]] + 0.1 * rng.normal(size=500)
>>> granger_causality(x, y)[1] < 0.01, granger_causality(y, x)[1] > 0.01
(True, True)

```
