"""
Predictive alarms from process data
===================================

Before an alarm is raised the process usually drifts towards the limit. A
classifier of trailing-window features estimates the risk that an alarm
will be raised within the next ten minutes, which can warn the operator
earlier — or show that the limit could be placed at a more informative point.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import plot_risk

res = ak.datasets.load_plant(days=28, state_based=True)
X, log = res.X, res.log
cut = "2025-03-17"

# [snippet:forecast]
targets = ["R.T.HI", "R.T.HH", "R.P.HI"]
fc = ak.AlarmForecaster(alarms=targets, horizon="10min", window=60, step=6)
fc.fit(X[X.index < cut], log.filter(end=cut))
print(fc.evaluate(X[X.index >= cut], log.filter(start=cut), threshold=0.5))
# [/snippet:forecast]

day = X.loc["2025-03-20":"2025-03-23"]
alarm_times = log.filter(alarms=targets, start=day.index[0], end=day.index[-1]).to_frame()["start"]
plot_risk(fc.risk(day), alarm_times)
plt.tight_layout()
plt.show()
