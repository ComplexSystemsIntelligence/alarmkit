"""
Hierarchical sequence mining
============================

In a large plant, alarms of distant units co-occur by chance and flood the
miner with spurious patterns. Mining top-down along the ISA-95 hierarchy keeps
a pattern of sensors only when the same pattern of their production units is
frequent; the spill-over between units becomes visible at the top, the
sensors that carry it at the bottom (thesis ch. 5).
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_parallel_sequences

res = ak.datasets.load_plant(days=28, state_based=True)
log = ak.DurationFilter(min_duration=10, max_duration="2h").fit_transform(ak.ChatterFilter().fit_transform(res.log))
log = log.alarms_only()

# [snippet:hier]
hm = ak.HierarchicalTemporalMiner(res.hierarchy, levels=("area", "punit", "alarm"), window="60s",
                                  min_count=10, min_support=0.0, min_confidence=0.02, max_length=3,
                                  max_duration=3600).fit(log)
flat = ak.MultiTemporalMiner(window="60s", min_count=10, min_support=0.0, min_confidence=0.02, max_length=3,
                             max_duration=3600).fit(log)
for lev, p in hm.patterns_.items():
    print(f"{lev:6s}: {int((p['k'] > 0).sum()):5d} patterns")
print(f"flat  : {int((flat.patterns_['k'] > 0).sum()):5d} patterns on the alarm level without the hierarchy")
cross = hm.crossings("alarm", "punit")
print(cross.head(8)[["pattern", "from_parent", "to_parent", "transition_confidence", "count"]].round(3)
      .to_string(index=False))
# [/snippet:hier]
plot_parallel_sequences(hm.patterns_["punit"], max_k=3, top=60)
plt.tight_layout()
plt.show()
