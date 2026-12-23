> The LSTM classifier of Dörgő, Pigler and Abonyi (2018) reads the first alarms after a fault, one by one, and returns the probability of each fault. It has three layers:

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/08_prediction/plot_03_lstm.html

# A recurrent network that reads alarm sequences

The LSTM classifier of Dörgő, Pigler and Abonyi (2018) reads the first alarms after a fault, one by one, and returns the probability of each fault. It has three layers:

1. **Embedding.** Every alarm is replaced by a short vector of numbers (here four). The vectors are learned; alarms that point to the same faults end up with similar vectors.

2. **LSTM.** A memory of 16 units is updated at every alarm. Gates, learned as well, decide for every unit how much of the new alarm is written into it and how much of its old content is kept. This lets the network keep an early alarm in mind while unrelated alarms pass.

3. **Softmax.** The state of the memory after the last alarm is turned into one probability per fault.

The example trains the network, shows how to read its training curves and its errors, and then asks it for its opinion after every single alarm of a sequence, which shows both what it has learned and where its confidence must not be trusted.

The package implements the network in numpy; no deep-learning framework is needed.

In the book

The method, its parameters and the reading of the results are explained in Chapter 9, *Predicting alarms*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 9.5, [A recurrent network that reads alarm sequences](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#sec-9-5)

- Section 9.6, [Training the network and reading its results](https://complexsystemsintelligence.github.io/alarmkit/book/09-predicting-alarms.html#sec-9-6)

```Python
import matplotlib.pyplot as plt
import numpy as np

import alarmkit as ak
from alarmkit.viz import [BRAND](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.BRAND.html#alarmkit.viz.BRAND), [PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE), [plot_confusion](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_confusion.html#alarmkit.viz.plot_confusion)

def fault_sequences(res, horizon="15min"):
    """The alarms of the first 15 minutes after each fault onset, labelled with the fault."""
    log = ak.ChatterFilter().fit_transform(res.log).alarms_only()
    df = log.to_frame()
    seqs, labels = , 
    for _, f in res.faults.iterrows():
        sub = df[(df["start"] >= f["start"]) & (df["start"] <= f["start"] + ak.to_timedelta(horizon))]
        if len(sub) >= 2:
            seqs.append(sub["alarm"].tolist())
            labels.append(int(f["fault_id"]))
    return ak.EpisodeSet.from_sequences(seqs, labels=labels)

```

## Training

The training sequences are the alarms of the first 15 minutes after each of the 320 faults of eight simulated weeks; the test sequences come from a different four-week simulation (168 faults). The network reads the first six alarms (`max_len=6`).

The network has about 1750 parameters and sees 256 training sequences (20 % are held out for validation), so it could learn them by heart. `validation_fraction` and `patience` prevent this: training stops when the loss on the held-out sequences has not improved for 25 epochs, and the best parameters are restored. A random forest on the *set* of the first six alarms is trained for comparison.

```Python
train = fault_sequences([ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=56, random_state=0, state_based=True))
test = fault_sequences([ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28, random_state=3, state_based=True))
lstm = ak.LSTMSequenceClassifier(embedding_dim=4, n_units=16, max_len=6, epochs=150, learning_rate=0.02,
                                 validation_fraction=0.2, patience=25, random_state=0)
lstm.fit(train, train.labels)
print(len(train), "training and", len(test), "test sequences")
print("LSTM accuracy:", round(lstm.score(test, test.labels), 3))
rf = ak.AlarmFaultClassifier(first_k=6).fit(train, train.labels)
print("bag of the first 6 alarms + random forest:", round(rf.score(test, test.labels), 3))
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(11, 4.2))
h = lstm.history_
axes[0].plot(h["epoch"], h["loss"], color=[BRAND](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.BRAND.html#alarmkit.viz.BRAND), label="training")
if "val_loss" in h:
    axes[0].plot(h["epoch"], h["val_loss"], color=[PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)[1], label="validation")
axes[0].set_xlabel("epoch")
axes[0].set_ylabel("cross-entropy")
axes[0].legend(frameon=False)
[plot_confusion](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_confusion.html#alarmkit.viz.plot_confusion)(test.labels, lstm.predict(test), labels=sorted(set(test.labels)), ax=axes[1])
fig.tight_layout()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 03 lstm](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_03_lstm_001.png)

```
320 training and 168 test sequences
LSTM accuracy: 0.911
bag of the first 6 alarms + random forest: 0.923

```

**The training curves (left).** Both losses start near 2.4, which is ln(11): the loss of a model that considers the eleven faults equally likely. The training loss falls fast and keeps falling. The validation loss follows for about ten epochs, flattens, has its minimum at epoch 56 and then *rises* while the training loss still improves. From that point the network memorises training sequences instead of learning what distinguishes the faults. Training stops at epoch 81 and the parameters of epoch 56 are kept.

**The confusion matrix (right).** 91 % of the test faults are classified correctly. Nine faults are recognised almost perfectly. Nearly all errors are in one cell: reboiler fouling (6) taken for cooler fouling (9). These are the two slow faults that have no stable alarm pattern ([fault characterisation](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/06_patterns/plot_02_fault_characterization.html#sphx-glr-auto-examples-06-patterns-plot-02-fault-characterization-py)). The classifier cannot separate what the alarms do not separate.

**The baseline.** The random forest, which ignores the order of the alarms, reaches 92 %. On this plant the order carries no extra information, and the simpler model is just as good. Always make this comparison.

## What does the network believe after each alarm?

A sequence of fault 3 (reactor coolant valve stuck closed) is shown to the network one alarm at a time.

```Python
case = next(e for e in test if e.states[:4] == ["R.T.HI", "R.CWT.HI", "R.T.HH", "R.P.HI"])
names = ak.datasets.PlantSimulator.fault_table().set_index("fault_id")["fault"]
belief = [np.vstack](https://numpy.org/doc/stable/reference/generated/numpy.vstack.html#numpy.vstack)([lstm.predict_proba([case.states[:k]])[0] for k in range(1, 7)])
for k in range(1, 7):
    best = int([np.argmax](https://numpy.org/doc/stable/reference/generated/numpy.argmax.html#numpy.argmax)(belief[k - 1]))
    print(f"{k}  {case.states[k - 1]:9s} -> F{lstm.classes_[best]} {names[lstm.classes_[best]]:35s} p = {belief[k - 1, best]:.2f}")
by_length = [[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(lstm.predict([e.states[:k] for e in test]) == [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(test.labels)) for k in range(1, 7)]
print("accuracy after 1..6 alarms:", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(by_length, 2))
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(11, 3.4))
shown = [c for c in [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(-belief.max(axis=0))[:4]]
for j, c in enumerate(shown):
    axes[0].plot(range(1, 7), belief[:, c], marker="o", ms=4, color=[PALETTE](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.PALETTE.html#alarmkit.viz.PALETTE)[j], label=f"F{lstm.classes_[c]}: {names[lstm.classes_[c]]}")
axes[0].set_xticks(range(1, 7), case.states[:6], rotation=30, ha="right", fontsize=7)
axes[0].set_ylabel("predicted probability")
axes[0].legend(frameon=False, fontsize=7)
axes[1].plot(range(1, 7), by_length, marker="o", color=[BRAND](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.BRAND.html#alarmkit.viz.BRAND))
axes[1].set_xlabel("number of alarms seen")
axes[1].set_ylabel("test accuracy")
axes[1].set_ylim(0, 1)
for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 03 lstm](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_03_lstm_002.png)

```
1  R.T.HI    -> F11 Coolant supply temperature high     p = 0.79
2  R.CWT.HI  -> F11 Coolant supply temperature high     p = 0.99
3  R.T.HH    -> F11 Coolant supply temperature high     p = 0.97
4  R.P.HI    -> F3 Reactor coolant valve stuck closed  p = 0.92
5  R.X.HI    -> F3 Reactor coolant valve stuck closed  p = 1.00
6  SP.T.HI   -> F3 Reactor coolant valve stuck closed  p = 1.00
accuracy after 1..6 alarms: [0.32 0.36 0.5  0.74 0.85 0.91]

```

The printed lines and the left panel tell a small story. After the reactor high temperature alarm the network names fault 11 (coolant supply temperature high) with a probability of 0.79; after the coolant temperature alarm it is 99 % sure. Both faults heat the reactor and raise the same three temperature alarms. The fourth alarm, the reactor **pressure**, occurs only when the valve is stuck, and the belief flips to fault 3 at once. The network has learned which alarm tells the two faults apart, and the figure shows it in a form an operator can follow.

It also shows a weakness. *99 % sure and wrong* after two alarms: the network was trained on six-alarm sequences only and treats a short sequence as a complete one. The right panel quantifies this. Shown one alarm, the network is right in 32 % of the test cases, with four alarms in 74 %, with six in 91 %. A classifier trained specifically on the first alarm reaches 67 % ([early isolation](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_02_early_isolation.html#sphx-glr-auto-examples-09-operator-plot-02-early-isolation-py)).

## Take-away

- Read the validation loss, not the training loss; use early stopping.

- Read the confusion matrix against the process: errors between faults that raise the same alarms cannot be trained away.

- Compare with an order-free baseline before concluding that a sequence model is needed.

- A softmax probability is not a calibrated confidence, least of all on inputs unlike the training data. For early use, train on short sequences.

- What the network learned about the *alarms* is analysed in [the embedding example](https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_01_embedding.html#sphx-glr-auto-examples-09-operator-plot-01-embedding-py).

**Total running time of the script:** (0 minutes 21.042 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
