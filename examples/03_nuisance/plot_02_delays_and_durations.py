"""
Delay-timers, durations and standing alarms
===========================================

Fleeting alarms clear before the operator can react, standing alarms stay
for hours. On- and off-delay timers and duration limits are the classic
remedies; replaying them on the recorded log shows what they would have
removed before anything is changed in the control system.
"""

import matplotlib.pyplot as plt
import numpy as np

import alarmkit as ak
from alarmkit.viz import plot_durations, plot_heatmap

log = ak.datasets.load_plant(days=28).log

# [snippet:stats]
print(ak.kpi.duration_statistics(log).round(3))
print(ak.kpi.stale_alarms(log, "24h").head(3))
# [/snippet:stats]

# %%
# What would delay-timers have done?
# ----------------------------------
# [snippet:whatif]
top = ak.kpi.top_bad_actors(log, 6)["alarm"].tolist()
wi = ak.rationalization.delay_what_if(log, alarms=top, on_delays=(0, 10, 30, 60), off_delays=(0, 30, 120))
best = wi[(wi.on_delay == 10) & (wi.off_delay == 120)].set_index("alarm")["reduction"]
print(best.round(2))
# [/snippet:whatif]
M = wi.pivot_table(index="alarm", columns=["on_delay", "off_delay"], values="reduction").loc[top]
M.columns = [f"on {a}s / off {b}s" for a, b in M.columns]
plot_heatmap(M, annotate=True, fmt="{:.2f}", label="share removed", vmin=0, vmax=1)
plt.tight_layout()

# %%
# Filtering fleeting and long-standing annunciations
# --------------------------------------------------
# [snippet:duration]
clean = ak.DurationFilter(min_duration=10, max_duration="2h").fit_transform(log)
print(len(log.alarms_only()), "->", len(clean.alarms_only()), "annunciations")
# [/snippet:duration]
plot_durations({"recorded": log, "after DurationFilter": clean})
_ = np.nan
plt.show()
