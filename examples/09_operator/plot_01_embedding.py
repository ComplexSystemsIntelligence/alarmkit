"""
What did the recurrent network learn about the alarms?
======================================================

A trained network is more than a classifier. Its first layer, the *embedding*,
holds one short vector per alarm (here four numbers), and these vectors were
shaped by training:

* an alarm that occurs with **one fault only** is pushed consistently in one
  direction, far from the others;
* an alarm that occurs with **every fault** is pulled in all directions and
  stays near the centre.

So the distance of an alarm from the centre says how much the alarm tells
about the fault. Principal component analysis (PCA) projects the four
dimensions onto a plane for plotting, and Hotelling's T² measures the distance
from the centre.

The same analysis of the network's *memory* (the activities of the 16 LSTM
units after the last alarm) shows how well the faults are separated and how
many units are really used.

The network is the one of :ref:`the LSTM example
<sphx_glr_auto_examples_08_prediction_plot_03_lstm.py>`.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 10,
   *Supporting the operator*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 10.3, `What the recurrent network learned <https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#sec-10-3>`__
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import PALETTE, plot_dendrogram, plot_embedding


def fault_sequences(res, horizon="15min"):
    log = ak.ChatterFilter().fit_transform(res.log).alarms_only()
    df = log.to_frame()
    seqs, labels = [], []
    for _, f in res.faults.iterrows():
        sub = df[(df["start"] >= f["start"]) & (df["start"] <= f["start"] + ak.to_timedelta(horizon))]
        if len(sub) >= 2:
            seqs.append(sub["alarm"].tolist())
            labels.append(int(f["fault_id"]))
    return ak.EpisodeSet.from_sequences(seqs, labels=labels)


train = fault_sequences(ak.datasets.load_plant(days=56, random_state=0, state_based=True))
lstm = ak.LSTMSequenceClassifier(embedding_dim=4, n_units=16, max_len=6, epochs=150, validation_fraction=0.2,
                                 patience=25, random_state=0).fit(train, train.labels)

# %%
# Embedding and activities
# ------------------------
#
# ``embedding_pca`` returns the position of every alarm on the first two
# principal components and its T², largest first. ``activity_pca`` does the
# same for the memory, one point per training sequence.

# [snippet:embedding]
ea = ak.EmbeddingAnalysis(lstm)
pc = ea.embedding_pca()
print(pc.head(8).round(2))
scores, eig = ea.activity_pca(train, train.labels)
print("eigenvalues of the LSTM activities:", eig[:8].round(3))
# [/snippet:embedding]

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
plot_embedding(pc, ax=axes[0], top=12)
for i, lab in enumerate(sorted(set(train.labels))):
    s = scores[scores["label"] == lab]
    axes[1].scatter(s["PC1"], s["PC2"], s=14, color=PALETTE[i % len(PALETTE)], label=f"F{lab}",
                    marker="os^D"[i // len(PALETTE)])
axes[1].legend(fontsize=7, frameon=False, ncol=2)
axes[1].set_xlabel("PC1 of the LSTM activities")
axes[1].set_ylabel("PC2")
fig.tight_layout()

# %%
# **The alarm map (left).** The labelled alarms are those farthest from the
# centre. The four with the largest T² are the mixer high temperature, the
# column bottom low level, the compressor low-low suction pressure and the
# reactor coolant high temperature. Each is the typical *first or second alarm
# of one particular fault*: seeing it almost decides the diagnosis. The crowd
# of unlabelled points near the origin are alarms that many faults raise. They
# tell the operator that something is wrong, not what.
#
# **The memory (right).** Every point is a fault sequence, coloured by its
# fault. Most faults form separate clouds; where two clouds touch, the network
# confuses the faults. The printed eigenvalues fall from 2.2 to 0.3 by the
# sixth component: five or six directions carry almost all the variation, so a
# network with 8 units instead of 16 would probably do as well.
#
# Alarms grouped by their meaning
# -------------------------------
#
# Clustering the embedding vectors groups alarms that play the same diagnostic
# role.

Z, names = ea.linkage()
plot_dendrogram(Z, names)
plt.tight_layout()
plt.show()

# %%
# The dendrogram differs from the :ref:`similarity map of co-occurrence
# <sphx_glr_auto_examples_05_correlation_plot_01_similarity_map.py>`. There,
# two alarms are similar if they are *active together*. Here they are similar
# if they *point to the same fault*, even if they are never active at the same
# time, for example two alarms that each announce the same fault on different
# occasions.
#
# Take-away
# ---------
#
# * Alarms with a large T² are diagnostic: candidates for a clear message and
#   a higher priority.
# * Alarms near the centre are common consequences: candidates for a lower
#   priority or for suppression during floods. This is evidence, not a
#   verdict: the map knows only the faults it was trained on.
# * The eigenvalues of the activities tell how large the network needs to be.
