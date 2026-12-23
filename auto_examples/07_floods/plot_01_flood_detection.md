> An operator can handle about one alarm in ten minutes over a shift, and a burst of a few more for a short time.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_01_flood_detection.html

# When was the operator flooded, and are two floods the same?

An operator can handle about one alarm in ten minutes over a shift, and a burst of a few more for a short time. ISA-18.2 and EEMUA 191 draw the line at **ten alarms in ten minutes**: from there on it is a *flood*, alarms are missed, and the alarm system no longer supports the operator. The flood ends when the rate falls below five.

This example

1. finds the floods of four weeks and looks at their size,

2. compares two floods of the same fault alarm by alarm, with the Smith–Waterman alignment.

The alignment is the basis of the next two examples, so it is worth seeing on one pair before it is applied to thousands.

In the book

The method, its parameters and the reading of the results are explained in Chapter 8, *Detecting, comparing and classifying alarm floods*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 8.2, [Detecting floods](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#sec-8-2)

- Section 8.3, [Measuring the similarity of two floods](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#sec-8-3)

```Python
import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import [PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE), [plot_alarm_rate](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_alarm_rate.html#alarmkit.viz.plot_alarm_rate), [plot_alignment](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_alignment.html#alarmkit.viz.plot_alignment)

res = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28, state_based=True)
log = ak.ChatterFilter().fit_transform(res.log)

```

## Detecting the floods

The chattering alarms are filtered first; a single chattering alarm can produce ten annunciations in ten minutes without any upset in the plant. `flood_episodes` turns every flood into a sequence of alarms. `unique=True` keeps each alarm at its first occurrence only, and `label` attaches the fault that was active (0: none).

```Python
floods = ak.detect_floods(log, threshold=10, window="10min")
print(len(floods), "floods;", floods[["n_alarms", "n_unique", "peak"]].describe().loc[["mean", "max"]].round(1))
eps = ak.flood_episodes(log, floods, label="fault_id", unique=True)
print(eps)
print(eps.to_log().to_frame().groupby("label").size().rename("alarms per label").head(12).to_dict())
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(9, 2.8))
week = log.filter(start="2025-03-17", end="2025-03-20")
[plot_alarm_rate](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_alarm_rate.html#alarmkit.viz.plot_alarm_rate)(week, "10min", ax=ax)
for _, f in floods[(floods.start >= "2025-03-17") & (floods.start < "2025-03-20")].iterrows():
    ax.axvspan(f["start"], f["end"], color=[PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)[3], alpha=0.3, lw=0)
fig.tight_layout()

```

![plot 01 flood detection](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_01_flood_detection_001.png)

```
100 floods;       n_alarms  n_unique  peak
mean      40.4       8.9  16.4
max      318.0      23.0  33.0
EpisodeSet(100 episodes, 58 states, length 2–43 (median 10), 10 labels)
{0: 78, 1: 249, 3: 195, 4: 129, 5: 83, 6: 25, 7: 38, 8: 191, 9: 21, 11: 17}

```

There are **100 floods in 28 days**, more than three a day. An average flood has 40 annunciations of 9 different alarms; the largest has 318 annunciations of 23 alarms. The difference between annunciations and different alarms is repetition: in a flood the same alarms return again and again.

In the figure the shaded intervals are floods. Between them the rate is close to zero. The plant is quiet most of the time and overwhelmed for short periods; an average alarm rate hides this completely.

Of the 100 floods, 83 have a fault behind them. The other 17 (label 0) come from load changes: nothing is broken, but many variables move at once.

## Aligning two floods of the same fault

Two floods of fault 3 (the reactor coolant valve stuck closed) are compared. `align` looks for the best matching stretch of the two sequences. A match scores +1, a skipped alarm costs 0.4, and pairing two different alarms costs 0.6.

```Python
same = [i for i, e in enumerate(eps) if e.label == 3]
a, b = eps[same[0]].states, eps[same[1]].states
score, pairs = [ak.floods.align](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.floods.align.html#alarmkit.floods.align)(a, b)
print("fault 3 floods:", a, b, sep="\n")
print("alignment score", score, "normalised similarity", round(score / min(len(a), len(b)), 2))
[plot_alignment](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_alignment.html#alarmkit.viz.plot_alignment)(a, b, pairs, names=("flood 1 (fault 3)", "flood 2 (fault 3)"))
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 01 flood detection](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_01_flood_detection_002.png)

```
fault 3 floods:
['K.P.HI', 'R.T.HI', 'R.CWT.HI', 'FT.L.LO', 'R.T.HH', 'R.P.HI', 'CL.T.HI', 'SP.T.HI', 'R.X.HI', 'SP.P.HI', 'CO.BL.HI']
['K.I.HI', 'K.P.LO', 'CO.BT.LO', 'CO.TT.LO', 'R.T.HI', 'R.CWT.HI', 'R.T.HH', 'R.P.HI', 'R.X.HI', 'CL.T.HI', 'SP.P.HI', 'SP.T.HI']
alignment score 4.8 normalised similarity 0.44

```

Read the two printed sequences. Both contain the reactor core of the fault: `R.T.HI`, `R.CWT.HI`, `R.T.HH`, `R.P.HI`, then the cooler and separator temperatures. But the first flood begins with a compressor pressure alarm and has a feed tank alarm in the middle; the second begins with four compressor and column alarms that the first does not have, and two of its alarms arrive in swapped order.

The figure shows what the alignment does with this: the lines connect the matched alarms, and the unmatched ones are skipped. The score is 4.8; divided by the length of the shorter flood (11) the similarity is **0.44**.

A similarity of 0.44 for two floods of the *same* fault is a sobering number, and a realistic one. The same fault at a different load, with a different disturbance in the background, gives a visibly different flood. Any method that recognises floods must live with this variation.

## Take-away

- Count floods and time in flood, not only the average alarm rate.

- Compare floods on first occurrences; repetitions carry no information about the cause.

- Even identical causes give floods that agree only in part. Whether the agreement is enough to recognise the cause is tested in [flood classification](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_03_flood_classification.html#sphx-glr-auto-examples-07-floods-plot-03-flood-classification-py).

**Total running time of the script:** (0 minutes 0.527 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
