"""
Quality versus quantity: before and after rationalisation
=========================================================

The same plant is simulated twice with the same faults and operating history:
once with the alarm configuration of a non-rationalised system (a chattering
motor-current alarm, a standing decanter alarm, a redundant temperature
pair) and once after rationalisation. The seven categories of metrics show
where the change is visible — and where a pure load metric hides it.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_durations, plot_eemua

# [snippet:twins]
before = ak.datasets.load_plant(days=28, nuisance=True)
after = ak.datasets.load_plant(days=28, nuisance=False)
cmp = ak.rationalization.compare_logs(before.log, after.log)
rows = ["n_annunciated", "avg_per_10min", "peak_per_10min", "pct_time_in_flood", "top10_share", "eemua_level",
        "top1_alarm", "n_chattering", "n_stale", "n_shelve_actions", "pct_alarms_in_normal_operation",
        "actionability", "median_ack_time_s"]
print(cmp[cmp["metric"].isin(rows)].round(3).to_string(index=False))
# [/snippet:twins]

# %%
# Two charts that tell different stories
# --------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
plot_eemua({"before": before.log, "after": after.log}, ax=axes[0])
plot_durations({"before": before.log, "after": after.log}, ax=axes[1])
fig.tight_layout()
plt.show()
