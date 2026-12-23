> Predict how an alarm sequence continues by alignment to past episodes. The past episodes are compressed (repetitions removed) and stored as a library.

Source: https://complexsystemsintelligence.github.io/alarmkit/api/generated/alarmkit.prediction.ProgressionPredictor.html

# alarmkit.prediction.ProgressionPredictor

classalarmkit.prediction.ProgressionPredictor(*n_matches=5*, *horizon=5*, *match=1.0*, *mismatch=-0.6*, *gap=-0.4*, *max_prefix=10*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#ProgressionPredictor)

Bases: `AccuracyScoreMixin`, [`ClassifierMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.ClassifierMixin.html#sklearn.base.ClassifierMixin), [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator)

Predict how an alarm sequence continues by alignment to past episodes.

The past episodes are compressed (repetitions removed) and stored as a library. The running sequence is aligned to every library episode with a local alignment that must end at the last observed alarm; the alarms that followed the aligned position in the best-matching episodes are the predicted progression, weighted by the alignment scores (Bántay et al., I&ECR 2023). There is no model to train and no parameter to tune beyond the alignment scores.

The original method compresses the log with the MDL-based GoKrimp algorithm and aligns globally (Needleman–Wunsch); this implementation stores the distinct run-length compressed episodes and uses a local alignment anchored at the last observed alarm, which needs no external library and answers in milliseconds.

Parameters:

**n_matches**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Number of best-matching episodes that vote.

**horizon**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Length of the predicted continuation.

**match, mismatch, gap**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Alignment scores.

continuation(*prefix*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#ProgressionPredictor.continuation)

Predicted progression: for each step ahead, the alarms with their weights.

matches(*prefix*)[[source]](https://complexsystemsintelligence.github.io/alarmkit/_modules/alarmkit/prediction.html#ProgressionPredictor.matches)

(score, library index, position after the aligned part), best first.
