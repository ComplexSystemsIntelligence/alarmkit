"""
Characteristic sequences by compression
=======================================

Grammar-based compression replaces the most frequent pair of adjacent alarms
with a new symbol again and again. The rules it creates are the
characteristic sub-sequences of the log — found without a support threshold
(Bántay et al., 2023). Here on the traces of the alkylation plant.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import BRAND

alk = ak.datasets.load_alkylation()

# [snippet:compress]
traces = alk.episodes(by="trace", min_events=2)
cp = ak.patterns.characteristic_patterns(traces, min_count=20)
print(len(traces), "traces;", len(cp), "characteristic patterns")
print(cp.head(10).assign(pattern=lambda d: d["pattern"].map(" > ".join)).round(3).to_string(index=False))
comp, grammar = ak.patterns.compress(traces, min_count=20)
raw = sum(len(ak.patterns.run_length_compress(s)) for s in traces.sequences)
print("symbols:", raw, "->", sum(len(s) for s in comp))
# [/snippet:compress]
top = cp.head(15)
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(range(len(top)), top["coverage"], color=BRAND)
ax.set_yticks(range(len(top)), top["pattern"].map(" > ".join), fontsize=7)
ax.invert_yaxis()
ax.set_xlabel("share of all events explained")
plt.tight_layout()
plt.show()
