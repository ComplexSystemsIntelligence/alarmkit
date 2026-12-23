> When a flood begins, the useful question is whether it has been seen before. If a library of past floods with known causes exists, the answer is a nearest- neighbour search: find the past flood most similar to the present one and…

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/07_floods/plot_03_flood_classification.html

# What is this flood? Early and open-set classification

When a flood begins, the useful question is whether it has been seen before. If a library of past floods with known causes exists, the answer is a nearest- neighbour search: find the past flood most similar to the present one and report its cause.

Two practical requirements go beyond plain classification.

- **Early**: the answer is worth most after the first few alarms, not when the flood is over. How good is it after one, two, three alarms?

- **Open-set**: a flood with a cause that is not in the library must not be given the name of the nearest known cause. The classifier needs a way to say “unknown”.

Eight weeks are simulated; the floods of the first half form the library, those of the second half are the test.

In the book

The method, its parameters and the reading of the results are explained in Chapter 8, *Detecting, comparing and classifying alarm floods*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 8.5, [Classifying a new flood early](https://complexsystemsintelligence.github.io/alarmkit/book/08-detecting-comparing-and-classifying-alarm.html#sec-8-5)

```Python
import matplotlib.pyplot as plt
import numpy as np

import alarmkit as ak
from alarmkit.viz import [plot_accuracy_curve](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_accuracy_curve.html#alarmkit.viz.plot_accuracy_curve)

res = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=56, state_based=True)
log = ak.ChatterFilter().fit_transform(res.log)
eps = ak.flood_episodes(log, label="fault_id", unique=True)
eps = eps.filter(mask=[e.label != 0 for e in eps])
n = len(eps) // 2
train, test = eps[:n], eps[n:]
test = test.filter(mask=[e.label in set(train.labels) for e in test])

```

## Complete floods

Four similarities, one nearest neighbour each. `tfidf` compares the counts of the alarms and gives little weight to alarms that occur in most floods.

```Python
for method in ("jaccard", "tfidf", "sw", "tsw"):
    clf = ak.FloodClassifier(method=method, n_neighbors=1).fit(train, train.labels)
    print(f"{method:8s} accuracy {clf.score(test, test.labels):.2f}")

```

```
jaccard  accuracy 0.90
tfidf    accuracy 0.88
sw       accuracy 0.72
tsw      accuracy 0.76

```

With the complete flood the set of alarms is again the best description (90 %), the frequency-weighted counts follow (88 %), and the alignments are clearly behind (72 % and 76 %). There are about ten classes, so guessing would give about 10 %.

## From the first alarms, and for unknown floods

`EarlyFloodClassifier` cuts every test flood to its first *n* alarms. In the second part fault 3 is removed from the library, and the threshold below which a flood is called unknown is varied.

```Python
curves = {}
for method in ("jaccard", "sw"):
    early = ak.EarlyFloodClassifier(ak.FloodClassifier(method=method, n_neighbors=1)).fit(train, train.labels)
    curves[method] = early.accuracy_curve(test, test.labels, n_alarms=[1, 2, 3, 4, 6, 8, 12, 20])
print(curves["sw"].round(2).to_string(index=False))
held_out = 3                                         # pretend fault 3 was never seen
known = train.filter(mask=[e.label != held_out for e in train])
is_new = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([e.label == held_out for e in test])
for thr in (0.4, 0.5, 0.6, 0.7):
    clf = ak.FloodClassifier(method="jaccard", n_neighbors=1, unknown_threshold=thr)
    pred = clf.fit(known, known.labels).predict(test)
    new, old = [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(pred[is_new] == "unknown"), [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(pred[~is_new] == "unknown")
    print(f"threshold {thr}: new fault flagged unknown {new:.2f}, known floods flagged unknown {old:.2f}")
[plot_accuracy_curve](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_accuracy_curve.html#alarmkit.viz.plot_accuracy_curve)(curves, x="n_alarms")
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 03 flood classification](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_03_flood_classification_001.png)

```
 n_alarms  accuracy
        1      0.38
        2      0.64
        3      0.74
        4      0.76
        6      0.78
        8      0.76
       12      0.72
       20      0.72
threshold 0.4: new fault flagged unknown 0.71, known floods flagged unknown 0.09
threshold 0.5: new fault flagged unknown 1.00, known floods flagged unknown 0.26
threshold 0.6: new fault flagged unknown 1.00, known floods flagged unknown 0.30
threshold 0.7: new fault flagged unknown 1.00, known floods flagged unknown 0.44

```

**Early classification.** With the alignment similarity the very first alarm already names the fault in 38 % of the floods, three alarms give 74 %, and beyond six alarms nothing is gained. The Jaccard curve starts lower, since one alarm is a poor set, crosses the alignment curve at about four alarms and ends above 85 %. The practical reading: *order* matters at the very beginning, *content* afterwards, and most of what the alarms can say about the cause has been said after half a dozen of them.

**Unknown floods.** The printed lines show the trade-off. At a threshold of 0.4, 71 % of the floods of the unseen fault are reported as unknown, and so are 9 % of the floods whose fault is in the library. At 0.5 every flood of the new fault is caught, at the price of calling a quarter of the known ones unknown. The two errors do not cost the same: an “unknown” leaves the operator where they would be without the tool, a wrong name misleads. The higher threshold is the safer one.

## Take-away

- A handful of labelled floods per cause is enough for a nearest-neighbour classifier, and its answer can be shown with the past floods it rests on.

- Evaluate the accuracy as a function of the number of alarms seen; the accuracy on complete floods says little about usefulness.

- Never deploy a classifier without the unknown option.

**Total running time of the script:** (0 minutes 40.577 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
