"""
A recurrent network for fault isolation
=======================================

The LSTM classifier of Dörgő, Pigler and Abonyi (2018) reads the first alarms
after a fault through an embedding layer and an LSTM layer and returns the
probability of each fault. Here it is trained on the alarm sequences of the
faults of the benchmark plant (the package implements it in numpy).
"""

import matplotlib.pyplot as plt
import numpy as np

import alarmkit as ak
from alarmkit.viz import BRAND, PALETTE, plot_confusion


def fault_sequences(res, horizon="15min"):
    """The alarms of the first 15 minutes after each fault onset, labelled with the fault."""
    log = ak.ChatterFilter().fit_transform(res.log).alarms_only()
    df = log.to_frame()
    seqs, labels = [], []
    for _, f in res.faults.iterrows():
        sub = df[(df["start"] >= f["start"]) & (df["start"] <= f["start"] + ak.to_timedelta(horizon))]
        if len(sub) >= 2:
            seqs.append(sub["alarm"].tolist())
            labels.append(int(f["fault_id"]))
    return ak.EpisodeSet.from_sequences(seqs, labels=labels)


# [snippet:train]
train = fault_sequences(ak.datasets.load_plant(days=56, random_state=0, state_based=True))
test = fault_sequences(ak.datasets.load_plant(days=28, random_state=3, state_based=True))
lstm = ak.LSTMSequenceClassifier(embedding_dim=4, n_units=16, max_len=6, epochs=150, learning_rate=0.02,
                                 validation_fraction=0.2, patience=25, random_state=0)
lstm.fit(train, train.labels)
print(len(train), "training and", len(test), "test sequences")
print("LSTM accuracy:", round(lstm.score(test, test.labels), 3))
rf = ak.AlarmFaultClassifier(first_k=6).fit(train, train.labels)
print("bag of the first 6 alarms + random forest:", round(rf.score(test, test.labels), 3))
# [/snippet:train]

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
h = lstm.history_
axes[0].plot(h["epoch"], h["loss"], color=BRAND, label="training")
if "val_loss" in h:
    axes[0].plot(h["epoch"], h["val_loss"], color=PALETTE[1], label="validation")
axes[0].set_xlabel("epoch")
axes[0].set_ylabel("cross-entropy")
axes[0].legend(frameon=False)
plot_confusion(test.labels, lstm.predict(test), labels=sorted(set(test.labels)), ax=axes[1])
fig.tight_layout()
_ = np.nan
plt.show()
