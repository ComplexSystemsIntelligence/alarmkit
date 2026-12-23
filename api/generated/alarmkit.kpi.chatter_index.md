> Chatter index ψ of each alarm (Kondaveeti et al., 2013; thesis app. 9.3). where n_r is the number of run lengths of r seconds. With tau=None all run lengths are used (the original index);

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.kpi.chatter_index.html

# alarmkit.kpi.chatter_index

alarmkit.kpi.chatter_index(*log*, *tau=None*, *min_count=2*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/kpi.html#chatter_index)

Chatter index ψ of each alarm (Kondaveeti et al., 2013; thesis app. 9.3).

$$
\psi_\tau = \sum_{r=1}^{\tau} P_{r,\tau}\,\frac{1}{r},\qquad
P_{r,\tau}=\frac{n_r}{\sum_{r'\le\tau} n_{r'}}
$$

where $n_r$ is the number of run lengths of $r$ seconds. With `tau=None` all run lengths are used (the original index); with a finite `tau` run lengths longer than `tau` are ignored (the modified index of the thesis, `tau=1200` s for the delayed-coker study). Run lengths are rounded up to whole seconds. ISA-18.2 regards an alarm with three or more activations a minute as chattering, which gives the cut-off $\psi = 3/60 = 0.05$ alarm/s.

```
>>> import pandas as pd
>>> log = AlarmLog(pd.DataFrame({"alarm": ["a"] * 4 + ["b"] * 2, "start": [0, 2, 4, 6, 0, 600]}))
>>> chatter_index(log).round(3).to_dict()
{'a': 0.5, 'b': 0.002}

```

## Examples using `alarmkit.kpi.chatter_index`

!

[Chattering alarms: the chatter index and run-length based cleaning](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/03_nuisance/plot_01_chatter_index.html)

Chattering alarms: the chatter index and run-length based cleaning
