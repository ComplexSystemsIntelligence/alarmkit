"""
Where should the rationalisation team start?
============================================

Rationalisation is the review of every alarm: does it need a response, is the
limit right, is the priority right, is it a duplicate? A team does this around
a table, and a plant has thousands of alarms. The log can set the agenda.

``rationalization_worksheet`` gathers, for every alarm, the evidence from the
earlier examples:

* ``share``: its part of the alarm load,
* ``chatter_index``: how much it repeats,
* ``max_duration_h``: its longest standing time,
* ``redundant_with``: the most similar alarm, if more than 80 % similar,
* ``suggestions``: what the numbers suggest,

and a ``review_score`` that orders the alarms. The score is a plain sum: ten
times the load share, plus the chatter index relative to its cut-off (at most
3), plus one point each for a redundant and for a stale alarm.

The plant is simulated *without* state-based alarming, as an alarm system
before rationalisation.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 10,
   *Supporting the operator*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 10.6, `The rationalisation worksheet <https://complexsystemsintelligence.github.io/alarmkit/book/10-supporting-the-operator.html#sec-10-6>`__
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import BRAND

res = ak.datasets.load_plant(days=28)

# %%
# The worksheet
# -------------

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

# %%
# Reading the top rows:
#
# * ``FT.F.LO`` raises 29 % of all annunciations alone. No rule flags it, as
#   it neither chatters nor stands; it is simply raised too often. The limit
#   is too close to normal operation.
# * ``K.I.HI`` is flagged as chattering *and* fleeting, with the matching
#   remedies (deadband or off-delay; on-delay).
# * ``K.I.LO`` and ``K.P.LL`` are 90 % similar: a compressor trip raises
#   both, every time. One of them can go, or the two can be grouped.
# * ``DC.T.HI`` was active for 130 hours at a stretch. An alarm that stands
#   for five days is not telling anybody anything.
#
# Each of these is an artefact that was built into the simulator on purpose,
# and the worksheet found them from the log alone.
#
# The figure shows the review order. The score falls quickly: a handful of
# alarms account for most of what there is to fix, the usual finding in alarm
# management.
#
# Take-away
# ---------
#
# * Start with the top ten of the worksheet; fixing them typically removes
#   most of the alarm load.
# * The suggestions are prompts for the team. Whether an alarm is needed is
#   decided by its consequence and its response, which the data do not know.
# * Re-run the worksheet after every round of changes.
