"""
The benchmark plant
===================

``PlantSimulator`` produces weeks of process data, the alarms that a master
alarm database raises on it, operator acknowledgements, shelving and
corrective actions — and the ground truth: which fault was active when each
alarm was raised.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_limits, plot_sunburst, plot_timeline

# [snippet:simulate]
res = ak.datasets.load_plant(days=28)            # cached PlantSimulator(days=28, random_state=0).run()
print(res.log)
print(res.X.shape, "samples x variables;", len(res.faults), "faults;", len(res.surges), "compressor surges")
print(res.faults["fault"].value_counts().head(4))
print(res.mad)
print(res.hierarchy)
# [/snippet:simulate]

# %%
# A fault and its alarms
# ----------------------
# [snippet:fault]
f = res.faults[res.faults["fault_id"] == 3].iloc[0]          # reactor coolant valve stuck closed
win = res.X.loc[f["start"] - ak.to_timedelta("20min"): f["end"] + ak.to_timedelta("40min")]
lim = res.mad.limits()["R.T"]
fig, axes = plt.subplots(2, 1, figsize=(9, 5.5), height_ratios=[1, 1.4])
plot_limits(win["R.T"], {"HI": lim["HI"], "HH": lim["HH"]}, labels=res.labels, ax=axes[0],
            title="Reactor temperature, fault 3 shaded")
plot_timeline(res.log, start=win.index[0], end=win.index[-1], ax=axes[1], color_by="punit")
# [/snippet:fault]
fig.tight_layout()

# %%
# Where do the alarms come from?
# ------------------------------
plot_sunburst(res.log, res.hierarchy, levels=("area", "punit", "tag"))
plt.show()
