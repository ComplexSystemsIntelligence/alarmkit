"""
Load-based metrics
==================

The metrics that most plants report: alarm rates per operator position,
peaks, floods and the share of the top alarms, compared with the targets of
ISA-18.2 and placed on the EEMUA 191 performance chart.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_alarm_rate, plot_eemua

res = ak.datasets.load_plant(days=28)
log = res.log

# [snippet:load]
m = ak.kpi.load_metrics(log, by="console")          # worst operator position
print(m.round(2))
bench = ak.isa_benchmark(log, by="console")
print(bench[["metric", "value", "target", "status"]].round(2).to_string(index=False))
# [/snippet:load]

# %%
# Alarm rate and floods
# ---------------------
week = log.filter(start="2025-03-10", end="2025-03-17")
plot_alarm_rate(week, "10min", by="console")
plt.legend(fontsize=7, frameon=False)

# %%
# The EEMUA chart of the two consoles
# -----------------------------------
# [snippet:eemua]
points = {}
for c in ("C1", "C2"):
    mc = ak.kpi.load_metrics(log.filter(console=c))
    points[f"console {c}"] = (mc["avg_per_10min"], mc["peak_per_10min"])
    print(c, round(mc["avg_per_10min"], 2), int(mc["peak_per_10min"]),
          ak.kpi.eemua_level(mc["avg_per_10min"], mc["peak_per_10min"]))
plot_eemua(points)
# [/snippet:eemua]
plt.show()
