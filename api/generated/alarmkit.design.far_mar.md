> Empirical false and missed alarm rate of a plain limit. with q and p the densities in normal and abnormal operation (thesis eqs. 2.1–2.2), estimated by the sample fractions.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.design.far_mar.html

# alarmkit.design.far_mar

alarmkit.design.far_mar(*normal*, *abnormal*, *limit*, *high=True*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/design.html#far_mar)

Empirical false and missed alarm rate of a plain limit.

$$
\mathrm{FAR}=\int_{x_{tp}}^{\infty} q(x)\,dx,\qquad
\mathrm{MAR}=\int_{-\infty}^{x_{tp}} p(x)\,dx
$$

with $q$ and $p$ the densities in normal and abnormal operation (thesis eqs. 2.1–2.2), estimated by the sample fractions.

```
>>> far_mar([0, 1, 2, 3], [2, 4, 5, 6], 2.5)
(0.25, 0.25)

```

## Examples using `alarmkit.design.far_mar`

!

[Where to put a limit: false alarms, missed alarms and detection delay](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/04_design/plot_01_far_mar.html)

Where to put a limit: false alarms, missed alarms and detection delay
