> Transfer entropy from binary sequence x to y in bits. with k past values of y and the value of x lagged by ell samples.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.transfer_entropy.html

# alarmkit.causality.transfer_entropy

alarmkit.causality.transfer_entropy(*x*, *y*, *k=1*, *lag=1*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/causality.html#transfer_entropy)

Transfer entropy from binary sequence `x` to `y` in bits.

$$
T_{x\to y}=\sum p(y_{t+1},\mathbf{y}_t^{(k)},x_{t+1-\ell})
\log_2\frac{p(y_{t+1}\mid \mathbf{y}_t^{(k)},x_{t+1-\ell})}{p(y_{t+1}\mid \mathbf{y}_t^{(k)})}
$$

with $k$ past values of `y` and the value of `x` lagged by $\ell$ samples.

```
>>> import numpy as np
>>> rng = np.random.default_rng(0)
>>> x = rng.integers(0, 2, 5000); y = np.r_[0, x[:-1]]
>>> transfer_entropy(x, y) > 0.9 > transfer_entropy(y, x)
True

```
