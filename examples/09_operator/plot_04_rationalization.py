"""
The rationalisation worksheet
=============================

The worksheet collects, alarm by alarm, the evidence that a rationalisation
team needs — load share, chatter index, fleeting share, standing time,
actionability, redundancy, presence in the master database — and suggests
what to review first.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import BRAND

res = ak.datasets.load_plant(days=28)

# [snippet:worksheet]
ws = ak.rationalization.rationalization_worksheet(res.log, res.mad)
cols = ["alarm", "count", "share", "chatter_index", "max_duration_h", "redundant_with", "suggestions"]
print(ws.head(8)[cols].round(3).to_string(index=False))
# [/snippet:worksheet]
top = ws.head(15)
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(range(len(top)), top["review_score"], color=BRAND)
ax.set_yticks(range(len(top)), top["alarm"], fontsize=7)
ax.invert_yaxis()
ax.set_xlabel("review score")
plt.tight_layout()
plt.show()
