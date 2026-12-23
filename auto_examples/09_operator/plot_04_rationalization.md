> Rationalisation is the review of every alarm: does it need a response, is the limit right, is the priority right, is it a duplicate? A team does this around a table, and a plant has thousands of alarms. The log can set the agenda.

Source: https://complexsystemsintelligence.github.io/alarmkit/auto_examples/09_operator/plot_04_rationalization.html

# Where should the rationalisation team start?

Rationalisation is the review of every alarm: does it need a response, is the limit right, is the priority right, is it a duplicate? A team does this around a table, and a plant has thousands of alarms. The log can set the agenda.

`rationalization_worksheet` gathers, for every alarm, the evidence from the earlier examples:

- `share`: its part of the alarm load,

- `chatter_index`: how much it repeats,

- `max_duration_h`: its longest standing time,

- `redundant_with`: the most similar alarm, if more than 80 % similar,

- `suggestions`: what the numbers suggest,

and a `review_score` that orders the alarms. The score is a plain sum: ten times the load share, plus the chatter index relative to its cut-off (at most 3), plus one point each for a redundant and for a stale alarm.

The plant is simulated *without* state-based alarming, as an alarm system before rationalisation.

In the book

The method, its parameters and the reading of the results are explained in Chapter 10, *Supporting the operator*, of the [companion book](https://complexsystemsintelligence.github.io/alarmkit/book/):

- Section 10.6, [The rationalisation worksheet](https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#sec-10-6)

```Python
import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import [BRAND](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.BRAND.html#alarmkit.viz.BRAND)

res = [ak.datasets.load_plant](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.datasets.load_plant.html#alarmkit.datasets.load_plant)(days=28)

```

## The worksheet

```Python
ws = [ak.rationalization.rationalization_worksheet](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.rationalization.rationalization_worksheet.html#alarmkit.rationalization.rationalization_worksheet)(res.log, res.mad)
cols = ["alarm", "count", "share", "chatter_index", "max_duration_h", "redundant_with", "suggestions"]
print(ws.head(8)[cols].round(3).to_string(index=False))
top = ws.head(15)
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(7, 4))
ax.barh(range(len(top)), top["review_score"], color=[BRAND](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.viz.BRAND.html#alarmkit.viz.BRAND))
ax.set_yticks(range(len(top)), top["alarm"], fontsize=7)
ax.invert_yaxis()
ax.set_xlabel("review score")
[plt.tight_layout](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.tight_layout.html#matplotlib.pyplot.tight_layout)()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 04 rationalization](https://complexsystemsintelligence.github.io/alarmkit/_images/sphx_glr_plot_04_rationalization_001.png)

```
   alarm  count  share  chatter_index  max_duration_h redundant_with                                                   suggestions
 FT.F.LO   5504  0.286          0.009           0.424
  K.I.HI   2001  0.104          0.072           0.006                chattering: add deadband or off-delay; fleeting: add on-delay
 FT.F.HI   2242  0.116          0.009           0.025
CO.BT.HI   1798  0.093          0.007           0.264
  K.I.LO     13  0.001          0.002           0.322  K.P.LL (0.90)                 redundant with K.P.LL (0.90): group or remove
  K.P.LL     12  0.001          0.000           0.296  K.I.LO (0.90)                 redundant with K.I.LO (0.90): group or remove
 DC.T.HI      9  0.000          0.000         129.747                              stale: review limit or use state-based alarming
CO.BT.LO   1212  0.063          0.008           1.838

```

Reading the top rows:

- `FT.F.LO` raises 29 % of all annunciations alone. No rule flags it, as it neither chatters nor stands; it is simply raised too often. The limit is too close to normal operation.

- `K.I.HI` is flagged as chattering *and* fleeting, with the matching remedies (deadband or off-delay; on-delay).

- `K.I.LO` and `K.P.LL` are 90 % similar: a compressor trip raises both, every time. One of them can go, or the two can be grouped.

- `DC.T.HI` was active for 130 hours at a stretch. An alarm that stands for five days is not telling anybody anything.

Each of these is an artefact that was built into the simulator on purpose, and the worksheet found them from the log alone.

The figure shows the review order. The score falls quickly: a handful of alarms account for most of what there is to fix, the usual finding in alarm management.

## Take-away

- Start with the top ten of the worksheet; fixing them typically removes most of the alarm load.

- The suggestions are prompts for the team. Whether an alarm is needed is decided by its consequence and its response, which the data do not know.

- Re-run the worksheet after every round of changes.

**Total running time of the script:** (0 minutes 0.340 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
