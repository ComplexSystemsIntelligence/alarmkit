"""
Designing operator displays from event scenarios
================================================

A scenario is handled well if the operator finds everything it needs on one
display. The frequent sequences of alarms and operator actions are the
scenarios (workflows); the displays should be the communities of the
transition network (Bántay and Abonyi, 2024). The example compares the usual
one-display-per-unit layout of the benchmark plant with displays proposed
from the data.
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.hmi import workflow_displays
from alarmkit.viz import plot_display_matrix

res = ak.datasets.load_plant(days=28, state_based=True)
log = ak.ChatterFilter().fit_transform(res.log).filter(kind=["alarm", "action"])


def unit_display(event):
    """The existing layout: one display per production unit, operator actions on a command display."""
    return "Commands" if event.startswith("OP.") else res.hierarchy.of(event, "punit")


# [snippet:workflows]
traces = log.segment("120s", min_events=3)                 # scenarios: alarms and actions together
workflows = ak.patterns.characteristic_patterns(traces, min_count=10)
workflows = workflows[workflows["length"] >= 3]
wd = workflow_displays(workflows, unit_display)
print(len(workflows), "workflows; displays needed with the unit layout:")
print(wd["n_displays"].value_counts().sort_index().to_dict())
# [/snippet:workflows]

# %%
# Displays as communities of the transition network
# --------------------------------------------------
# [snippet:design]
designer = ak.DisplayDesigner(max_events=12, min_events=3, min_count=5).fit(traces)
print(designer.compare(unit_display, workflows).round(2))
print(designer.displays_[["events", "ratio", "members"]].to_string())
# [/snippet:design]

fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
plot_display_matrix(designer.graph_, unit_display, ax=axes[0], title="one display per production unit")
plot_display_matrix(designer.graph_, designer.display_of_, ax=axes[1], title="proposed displays")
fig.tight_layout()
plt.show()
