"""
From the next event to scenarios: sequences and event trees
===========================================================

A next-event model can be rolled forward to predict a whole operation
sequence (Dörgő and Abonyi, 2019), and its probabilities can be read as a
tree of the possible continuations instead of a single guess (Abonyi et al.,
2021). The tree also shows the unlikely branches, which is where the risk is.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.prediction import event_tree, predict_sequence, sequence_metrics
from alarmkit.viz import plot_event_tree

alk = ak.datasets.load_alkylation()
traces = alk.episodes(by="trace", min_events=2)
n = int(0.7 * len(traces))
train, test = traces[:n], traces[n:]

# [snippet:rollout]
model = ak.NextAlarmPredictor(max_order=2, dedupe=True).fit(train)
cases = [ak.patterns.run_length_compress(e.states) for e in test]
cases = [c for c in cases if len(c) >= 5]
for k in (1, 2, 3):                                # events observed before the prediction
    pred = [[e for e, _ in predict_sequence(model, c[:k], horizon=3)] for c in cases]
    m = sequence_metrics(pred, [c[k:k + 3] for c in cases])
    print(k, "observed:", {key: round(v, 3) for key, v in m.items()})
# [/snippet:rollout]

# %%
# The tree of continuations
# -------------------------
# [snippet:tree]
prefix = ["A235"]
tree = event_tree(model, prefix, depth=3, top=3, min_probability=0.05)
print(tree[tree["leaf"]].sort_values("path_probability", ascending=False)
      [["path", "path_probability"]].head(6).round(3).to_string(index=False))
# [/snippet:tree]
plot_event_tree(tree, prefix)
plt.tight_layout()
plt.show()
