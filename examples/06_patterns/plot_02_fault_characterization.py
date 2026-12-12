"""
Characterising faults by the sequences that follow them
=======================================================

With the faults inserted into the log as events, the frequent sequences that
start with a fault describe its consequences. Faults followed by many and
long sequences are hard to diagnose and spill over the plant; faults with
similar alarm sets are hard to tell apart (thesis ch. 4.3.5).
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_fault_complexity, plot_heatmap

res = ak.datasets.load_plant(days=28, state_based=True)
log = ak.patterns.add_fault_events(ak.ChatterFilter().fit_transform(res.log).alarms_only(), res.faults)
faults = [f"F{i}" for i in range(1, 12)]

# [snippet:complexity]
m = ak.MultiTemporalMiner(window="10min", min_support=0.0, min_count=3, min_confidence=0.3, max_length=3,
                          start_states=faults, max_duration=3600).fit(log)
cx = ak.diagnosis.fault_complexity(m.patterns_, faults)
print(cx.round(3).to_string(index=False))
# [/snippet:complexity]

# %%
# Similar faults and first alarms
# -------------------------------
# [snippet:similarity]
traces = res.log.alarms_only().segment("60s", min_events=2)
df = res.log.to_frame()
labels = []
for e in traces:
    lab = df[(df["start"] >= e.times[0]) & (df["start"] <= e.times[-1]) & (df["fault_id"] != 0)]["fault_id"]
    labels.append(int(lab.mode().iloc[0]) if len(lab) else 0)
fault_traces = traces.with_labels(labels).filter(mask=[lab != 0 for lab in labels])
sim = ak.diagnosis.fault_similarity(fault_traces, min_share=0.3)
print(ak.diagnosis.first_alarm_types(fault_traces).to_string(index=False))
# [/snippet:similarity]
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
plot_fault_complexity(cx, ax=axes[0])
plot_heatmap(sim, ax=axes[1], vmin=0, vmax=1, annotate=True, fmt="{:.2f}", label="Jaccard similarity of alarm sets")
fig.tight_layout()
plt.show()
