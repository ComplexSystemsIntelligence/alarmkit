"""
Finding recurring patterns by compression
=========================================

A text compressor works by finding what repeats. The same idea finds the
recurring patterns of an alarm log, with almost no parameters.

The method (Re-Pair) is three lines long: find the most frequent pair of
neighbouring symbols, replace it everywhere by a new symbol, repeat. Take the
traces ``abcab``, ``abcd`` and ``cab``. The pair ``ab`` occurs four times and
becomes ``R0``; then ``R0 c`` occurs twice and becomes ``R1``. The new
symbols, ``R0 = ab`` and ``R1 = abc``, are the *characteristic patterns*:
sequences of any length that recur as a block.

The log is that of an industrial alkylation plant. It contains alarms
(``A...``) and operator actions (``O...``) but no return-to-normal times, so
interval relations cannot be used; the order of events is enough for
compression.

.. admonition:: In the book

   The method, its parameters and the reading of the results are explained in Chapter 7,
   *Mining temporal patterns and suppressing predictable alarms*, of the `companion book <https://complexsystemsintelligence.github.io/alarmkit/book/>`__:

   * Section 7.8, `Compressing alarm traces into a grammar <https://complexsystemsintelligence.github.io/alarmkit/book/07-mining-temporal-patterns-and-suppressing.html#sec-7-8>`__
"""

import matplotlib.pyplot as plt

import alarmkit as ak
from alarmkit.viz import BRAND

alk = ak.datasets.load_alkylation()

# %%
# Patterns and compression of 2726 traces
# ---------------------------------------
#
# A pair must occur at least 20 times to become a pattern. ``coverage`` is the
# share of all events of the log that lie inside occurrences of the pattern.

# [snippet:compress]
traces = alk.episodes(by="trace", min_events=2)
cp = ak.patterns.characteristic_patterns(traces, min_count=20)
print(len(traces), "traces;", len(cp), "characteristic patterns")
print(cp.head(10).assign(pattern=lambda d: d["pattern"].map(" > ".join)).round(3).to_string(index=False))
comp, grammar = ak.patterns.compress(traces, min_count=20)
raw = sum(len(ak.patterns.run_length_compress(s)) for s in traces.sequences)
print("symbols:", raw, "->", sum(len(s) for s in comp))
# [/snippet:compress]
top = cp.head(15)
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(range(len(top)), top["coverage"], color=BRAND)
ax.set_yticks(range(len(top)), top["pattern"].map(" > ".join), fontsize=7)
ax.invert_yaxis()
ax.set_xlabel("share of all events explained")
plt.tight_layout()
plt.show()

# %%
# The grammar has 115 patterns and shortens the traces by 30 % (27,165 to
# 18,924 symbols). Two kinds of patterns lead the list:
#
# * The **alarm pair** A309 and A330, in both orders, in about 550 traces.
#   Two alarms that always come together, in no fixed order, are raised by
#   the same cause; one of them is a candidate for removal or grouping.
# * **Operator routines** such as O1084 > O1085: the same actions in the same
#   order, hundreds of times. A routine this stable belongs in a procedure, or
#   in the control system.
#
# Take-away
# ---------
#
# * Compression needs only the order of events and one threshold. It is the
#   quickest first look at a new log.
# * The patterns feed later steps: they define scenarios
#   (:ref:`log partition <sphx_glr_auto_examples_06_patterns_plot_06_log_partition.py>`)
#   and shorten the sequences for prediction.
