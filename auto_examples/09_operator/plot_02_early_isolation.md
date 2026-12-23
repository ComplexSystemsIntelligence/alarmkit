> After a fault the alarms arrive one by one, and every alarm takes time. How many alarms are needed before the fault can be named? The experiment is simple: train a classifier on the first k alarms of each fault sequence, for k =…

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_02_early_isolation.html

# How early can a fault be named?

After a fault the alarms arrive one by one, and every alarm takes time. How many alarms are needed before the fault can be named?

The experiment is simple: train a classifier on the first *k* alarms of each fault sequence, for k = 1, 2, 3, 5, 8, 12, and measure the accuracy on faults from a different simulation. Two descriptions of the first alarms are compared:

- **bag**: which alarms occurred (order ignored),

- **ngram**: which alarms occurred, and which alarm directly followed which.

The classifier is a random forest. If the order of the alarms mattered, the n-gram curve would lie above the bag curve.

In the book

The method, its parameters and the reading of the results are explained in Chapter 10, *Supporting the operator*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 10.2, [Isolating faults from the first alarms](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#sec-10-2)

```Python
import matplotlib.pyplot as plt
import pandas as pd

import alarmkit as ak
from alarmkit.viz import [PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)

def fault_sequences(res, horizon="15min"):
    log = ak.ChatterFilter().fit_transform(res.log).alarms_only()
    df = log.to_frame()
    seqs, labels = , 
    for _, f in res.faults.iterrows():
        sub = df[(df["start"] >= f["start"]) & (df["start"] <= f["start"] + ak.to_timedelta(horizon))]
        if len(sub) >= 2:
            seqs.append(sub["alarm"].tolist())
            labels.append(int(f["fault_id"]))
    return ak.EpisodeSet.from_sequences(seqs, labels=labels)

train = fault_sequences([ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=56, random_state=0, state_based=True))
test = fault_sequences([ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28, random_state=3, state_based=True))

```

## Accuracy against the number of alarms

The second print lists the alarms the five-alarm classifier relies on most.

```Python
rows = 
for k in (1, 2, 3, 5, 8, 12):
    for rep in ("bag", "ngram"):
        clf = ak.AlarmFaultClassifier(representation=rep, first_k=k).fit(train, train.labels)
        rows.append({"first_k": k, "representation": rep, "accuracy": clf.score(test, test.labels)})
res = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(rows).pivot(index="first_k", columns="representation", values="accuracy")
print(res.round(3))
imp = ak.AlarmFaultClassifier(first_k=5).fit(train, train.labels).feature_importance().head(8)
print(imp.round(3))
ax = res.plot(marker="o", color=[PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)[:2], figsize=(6, 3.2))
ax.set_xlabel("number of first alarms used")
ax.set_ylabel("accuracy on unseen faults")
ax.set_ylim(0, 1)
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 02 early isolation](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_02_early_isolation_001.png)

```
representation    bag  ngram
first_k
1               0.673  0.673
2               0.863  0.875
3               0.875  0.887
5               0.917  0.905
8               0.940  0.935
12              0.935  0.929
R.CWT.HI    0.097
PH.T.HI     0.090
R.T.HH      0.080
DC.L.LO     0.066
MX.T.HI     0.063
FT.L.HI     0.050
R.T.HI      0.049
CO.BL.LO    0.048
dtype: float64

```

The curve rises steeply and then flattens:

- **one alarm: 67 %.** Two faults out of three announce themselves with a characteristic first alarm.

- **two alarms: 86 %, five: 92 %, eight: 94 %.** After that, nothing.

- **Order adds one point** at two and three alarms and nothing later.

In this plant the first alarm of a fault arrives a median 40 seconds after the fault, the fifth after about four minutes. So a suggestion that is right nine times out of ten is available four minutes into the upset, while the flood is still building.

The most important alarms are the coolant, preheater and reactor high-high temperature alarms. They are the entry points of the faults of the reaction section, which share most of their later alarms; the classifier leans on whatever tells them apart at the start.

## Take-away

- Measure the accuracy as a function of the number of alarms; this curve, together with the timing of the alarms, says what decision support is possible.

- If one alarm already gives a good accuracy, a first-out display is worth having. If the curve is flat and low, the alarms do not identify the faults, and no classifier will help; improve the alarms (limit design).

- Compare with the recurrent network on the same data ([LSTM](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_03_lstm.html#sphx-glr-auto-examples-08-prediction-plot-03-lstm-py)).

**Total running time of the script:** (0 minutes 6.192 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
