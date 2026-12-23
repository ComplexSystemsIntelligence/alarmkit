> Alarm suppression rules from multi-temporal patterns (thesis, ch. 4.3.6). A pattern Φ_k-1oversetR_kRightarrows_k whose transition confidence exceeds min_confidence predicts s_k;

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.SuppressionRules.html

# alarmkit.patterns.SuppressionRules

classalarmkit.patterns.SuppressionRules(*min_confidence=0.8*, *min_count=3*, *min_length=1*, *exclude=None*, *exclude_repeats=True*, *miner=None*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#SuppressionRules)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Alarm suppression rules from multi-temporal patterns (thesis, ch. 4.3.6).

A pattern $\Phi_{k-1}\overset{R_k}{\Rightarrow}s_k$ whose transition confidence exceeds `min_confidence` predicts $s_k$; an annunciation of $s_k$ that completes such a chain is *suppressible*. Only correctly predicted annunciations are suppressed, so an unexpected alarm is always shown; the rules must still be reviewed by a safety expert (`review` column).

Parameters:

**min_confidence**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Transition-confidence threshold (thesis: 0.8).

**min_count**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Minimum support of a rule.

**min_length**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Minimum number of transitions of the pattern (1 = pairs).

**exclude**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list), `optional`

States that must never be suppressed (e.g. priority-1 alarms).

**exclude_repeats**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Drop rules whose consequent already occurs in the antecedent: the repetitions of an alarm are the business of chattering filters and delay-timers, not of suppression rules.

**miner**[`MultiTemporalMiner`](https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.patterns.MultiTemporalMiner.html#alarmkit.patterns.MultiTemporalMiner), `optional`

Miner used by `fit()` (default settings otherwise).

Attributes:

**rules_**`DataFrame`

`rule`, `antecedent`, `relation`, `consequent`, `transition_confidence`, `count`, `k`, `review`.

apply(*log*, *approved_only=False*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#SuppressionRules.apply)

Mark the annunciations that the rules predict (column `suppressed` and `rule`).

approve(*rules*, *status='approved'*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#SuppressionRules.approve)

Record the expert review of rules (ids).

report(*log*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/patterns.html#SuppressionRules.report)

Suppressed and shown annunciations per consequent alarm (Fig. 4.12 of the thesis).
