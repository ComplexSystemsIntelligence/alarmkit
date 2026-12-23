> Operator displays are usually drawn unit by unit: a display for the reactor, one for the column, and so on. Upsets do not stay within a unit.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_05_display_design.html

# Do the displays fit the scenarios?

Operator displays are usually drawn unit by unit: a display for the reactor, one for the column, and so on. Upsets do not stay within a unit. When a scenario runs across three units, the operator pages between three displays while handling it.

The idea of Bántay and Abonyi (2024) is to measure this and to let the data propose a better grouping:

1. the **workflows** are the frequent sequences of alarms and operator actions;

2. the events and the transitions between them form a network;

3. a good display is a *community* of this network: many transitions inside, few across its border.

For a display, the ratio (transitions crossing its border) / (transitions inside) should be small; the sum of the ratios over all displays is the *community coefficient* of a layout.

In the book

The method, its parameters and the reading of the results are explained in Chapter 10, *Supporting the operator*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 10.5, [Displays that follow the scenarios](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#sec-10-5)

```Python
import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.hmi import [workflow_displays](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.hmi.workflow_displays.html#alarmkit.hmi.workflow_displays)
from alarmkit.viz import [plot_display_matrix](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_display_matrix.html#alarmkit.viz.plot_display_matrix)

res = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28, state_based=True)
log = ak.ChatterFilter().fit_transform(res.log).filter(kind=["alarm", "action"])

def unit_display(event):
    """The existing layout: one display per production unit, operator actions on a command display."""
    return "Commands" if event.startswith("OP.") else res.hierarchy.of(event, "punit")

```

## How well does the unit layout serve the workflows?

The existing layout has one display per production unit and one for the operator commands. The workflows are found by compression.

```Python
traces = log.segment("120s", min_events=3)                 # scenarios: alarms and actions together
workflows = [ak.patterns.characteristic_patterns](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.characteristic_patterns.html#alarmkit.patterns.characteristic_patterns)(traces, min_count=10)
workflows = workflows[workflows["length"] >= 3]
wd = [workflow_displays](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.hmi.workflow_displays.html#alarmkit.hmi.workflow_displays)(workflows, unit_display)
print(len(workflows), "workflows; displays needed with the unit layout:")
print(wd["n_displays"].value_counts().sort_index().to_dict())

```

```
22 workflows; displays needed with the unit layout:
{1: 2, 2: 20}

```

Of the 22 workflows, **20 need two displays** and only 2 fit on one. This is by construction: with the commands on their own display, every workflow that contains an action needs at least two.

## Displays proposed from the data

`DisplayDesigner` partitions the network into communities of at most 12 events and compares the result with the existing layout.

```Python
designer = ak.DisplayDesigner(max_events=12, min_events=3, min_count=5).fit(traces)
print(designer.compare(unit_display, workflows).round(2))
print(designer.displays_[["events", "ratio", "members"]].to_string())
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(11, 5.2))
[plot_display_matrix](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_display_matrix.html#alarmkit.viz.plot_display_matrix)(designer.graph_, unit_display, ax=axes[0], title="one display per production unit")
[plot_display_matrix](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.plot_display_matrix.html#alarmkit.viz.plot_display_matrix)(designer.graph_, designer.display_of_, ax=axes[1], title="proposed displays")
fig.tight_layout()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![one display per production unit, proposed displays](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_05_display_design_001.png)

```
                          existing  proposed
n_displays                   12.00      7.00
largest_display              13.00     11.00
community_coefficient      1778.50     11.93
mean_ratio                  148.21      1.70
internal_share                0.12      0.56
displays_per_workflow         1.91      1.27
switches_per_workflow         3.09      0.95
workflows_on_one_display      0.09      0.73
    events     ratio                                                                                                     members
D5      11  0.977778          [CL.T.HI, FT.L.HH, K.I.LO, K.P.LL, K.T.HI, K.T.LO, OP.K_RESTART, R.P.HI, R.X.HI, SP.P.HI, SP.T.HI]
D3       4  1.167476                                                                        [CO.BL.HI, FT.L.LO, R.L.HI, SP.L.HI]
D1       9  1.433126                    [CO.BT.HI, DC.T.LO, K.I.HI, K.P.HI, OP.REBOILER_SWITCH, PH.T.HI, R.P.LL, R.T.LL, R.T.LO]
D4      11  1.574924          [CL.T.LO, CO.BL.LO, FT.L.HI, MX.T.HI, R.CWT.LO, R.L.LO, R.P.LO, R.X.LO, SP.L.LO, SP.P.LO, SP.T.LO]
D6       6  1.972222                                       [CO.P.HI, CO.RF.LO, CO.TT.HI, CO.X.LO, DC.L.HI, OP.REFLUX_SPARE_PUMP]
D2      11  2.115248  [CO.BL.LL, CO.BT.LO, CO.P.LO, CO.TT.LO, CO.X.HI, DC.L.LO, K.P.LO, OP.DC_MANUAL, PH.T.LO, RC.F.LO, SP.L.HH]
D7       5  2.692308                                                   [OP.PH_MANUAL, OP.UTILITY_CALL, R.CWT.HI, R.T.HH, R.T.HI]

```

The comparison table, row by row:

- **7 displays instead of 12**, none larger than 11 events.

- `internal_share`: 56 % of all transitions now stay inside a display, against 12 %.

- `workflows_on_one_display`: 73 % against 9 %.

- `switches_per_workflow`: on average one display change instead of three.

The member lists show what the proposed displays are. D6 holds the reflux flow, column top and decanter level alarms *and the command that starts the spare reflux pump*: everything for a reflux pump trip. D5 holds the compressor alarms with the restart command.

In the figure, events are ordered by display and each display is a frame. Cells inside the frames are transitions the operator can follow without paging. On the left (unit layout) the dark cells are scattered outside the frames; on the right most of them are inside.

## Take-away

- Check an existing layout against the workflows of the plant; the number of displays per workflow is easy to compute and easy to explain.

- The proposed groups are candidates for abnormal-situation overview displays. They do not replace the unit displays used in normal operation.

- Operators judge displays; the data only say where the paging is.

**Total running time of the script:** (0 minutes 0.621 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
