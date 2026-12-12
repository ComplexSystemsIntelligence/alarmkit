"""
What the recurrent network learned about the alarms
===================================================

The embedding layer of the trained LSTM maps every alarm into a small vector
space. Alarms that point to the same faults lie close together, and alarms
far from the centre (large Hotelling :math:`T^2`) are the most informative
for the classification — a data-driven hint for prioritisation. The
activities of the LSTM units show how well the faults separate and how many
units the problem needs (Dörgő, Pigler & Abonyi, 2018).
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

Z, names = ea.linkage()
plot_dendrogram(Z, names)
plt.tight_layout()
plt.show()
