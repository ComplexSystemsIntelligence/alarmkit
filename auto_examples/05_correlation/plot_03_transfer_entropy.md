> If alarm B regularly follows alarm A, does A cause B, or do both follow a third event? Counting transitions cannot tell.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/05_correlation/plot_03_transfer_entropy.html

# Cause or coincidence? Transfer entropy and Granger causality

If alarm B regularly follows alarm A, does A cause B, or do both follow a third event? Counting transitions cannot tell. *Transfer entropy* asks a sharper question: does knowing the past of A reduce the uncertainty about the next value of B **beyond what the past of B itself already tells**?

Two extreme cases give the scale. If B simply repeats a random A one step later, the transfer entropy from A to B is 1 bit and from B to A it is 0. If the two are independent, both are 0. Alarm data are always close to zero in absolute terms, because an alarm is inactive most of the time and there is little uncertainty to remove. What matters is the comparison between pairs and with chance.

The example analyses seven temperature and pressure alarms of the reaction section, and then asks the same question of the process variables with the linear Granger test.

In the book

The method, its parameters and the reading of the results are explained in Chapter 6, *Finding related alarms and the paths of propagation*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 6.3, [Direction of information flow](https://complexsystemsintelligence.github.io/alarmkit/book/06-finding-related-alarms-and-the.html#sec-6-3)

```Python
import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import [plot_heatmap](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_heatmap.html#alarmkit.viz.plot_heatmap)

res = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28)
log = ak.ChatterFilter().fit_transform(res.log)

```

## Transfer entropy between alarms

Bins of 30 seconds, histories of two bins, a lag of two bins (one minute). Each value is compared with 19 *surrogates* in which the source alarm is shifted randomly in time; the p-value is the share of surrogates that reach the observed value, so 0.05 is the smallest possible value here and means “larger than every surrogate”.

```Python
alarms = ["R.CWT.HI", "R.T.HI", "R.P.HI", "SP.T.HI", "SP.P.HI", "CL.T.HI", "K.T.HI"]
te = [ak.causality.transfer_entropy_matrix](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.transfer_entropy_matrix.html#alarmkit.causality.transfer_entropy_matrix)(log, alarms, freq="30s", mode="active", k=2, lag=2, n_surrogates=19)
print(te.head(8).round(4).to_string(index=False))

```

```
  source  target     te  p_value
 CL.T.HI SP.T.HI 0.0025     0.05
 CL.T.HI SP.P.HI 0.0021     0.05
  R.P.HI SP.T.HI 0.0021     0.05
R.CWT.HI  R.P.HI 0.0021     0.05
  R.T.HI  R.P.HI 0.0020     0.05
 SP.T.HI SP.P.HI 0.0018     0.05
  R.T.HI CL.T.HI 0.0018     0.05
  R.P.HI SP.P.HI 0.0016     0.05

```

The strongest flows run from the cooler outlet temperature to the separator temperature and pressure, from the reactor pressure to the separator, and from the coolant and reactor temperature to the reactor pressure. All are larger than every surrogate. They follow the process: coolant -> reactor temperature -> reactor pressure -> cooler -> separator.

The values themselves, around 0.002 bits per 30 seconds, look negligible. Do not read them as effect sizes. Read the *order* of the pairs and their significance.

## The matrix

Rows are sources, columns targets.

```Python
M = te.pivot(index="source", columns="target", values="te").loc[alarms, alarms].fillna(0)
[plot_heatmap](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_heatmap.html#alarmkit.viz.plot_heatmap)(M, annotate=True, fmt="{:.3f}", label="transfer entropy (bits)")
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 03 transfer entropy](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_03_transfer_entropy_001.png)

The matrix is not symmetric, which is the point: the row of the cooler temperature is darker than its column, so it gives more than it receives.

## The linear view: Granger causality of the process variables

Where the measurements behind the alarms are available, the Granger test asks the same question with linear models: does the past of x improve the prediction of y?

```Python
X = res.X[["R.CWT", "R.T", "R.P", "CL.T", "SP.T", "SP.P"]]
g = [ak.causality.granger_matrix](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.causality.granger_matrix.html#alarmkit.causality.granger_matrix)(X, order=2, step=12)           # one-minute sampling
print(g.head(6).round(3).to_string(index=False))

```

```
source target        F  p_value  significant
  CL.T   SP.T 2992.375      0.0         True
  SP.T   CL.T 1402.847      0.0         True
   R.P   SP.T 1133.457      0.0         True
   R.P   CL.T  815.070      0.0         True
   R.T   SP.T  588.828      0.0         True
   R.P   SP.P  556.152      0.0         True

```

The strongest relation is again cooler temperature -> separator temperature. But the reverse direction is significant too, about half as strong. This is not an error. The gas recycle and the control loops carry effects back upstream, and in a plant with recycles every pairwise causality measure shows such feedback as two-way causation. The alarm-based analysis, which sees only the excursions beyond the limits, gave the cleaner picture here.

Take-away

Use these methods for a handful of alarms around a specific question, not for a whole plant, and treat the result as a hypothesis for the process engineer. No statistic computed from one recorded period proves causation.

**Total running time of the script:** (0 minutes 14.075 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
