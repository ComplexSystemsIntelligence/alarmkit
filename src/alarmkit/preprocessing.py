"""Cleaning of alarm logs and feature extraction for scikit-learn models.

Log transformers take and return :class:`~alarmkit.log.AlarmLog` objects and
compose in a :class:`sklearn.pipeline.Pipeline`; vectorizers turn episodes
(traces, floods) into numeric matrices; window transformers turn process data
into the features of alarm design and early warning.
"""

from __future__ import annotations

from collections import Counter

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

from .log import AlarmLog, as_episodes, as_sequences, to_timedelta

__all__ = ["ChatterFilter", "DurationFilter", "DelayTimerFilter", "TraceSegmenter", "FloodSegmenter",
           "Deduplicator", "BagOfAlarms", "SequenceVectorizer", "FirstAlarmsEncoder", "EpisodeFeatures",
           "MaxMinWindowFeatures", "RollingFeatures", "extrema_dataset"]


class _LogTransformer(TransformerMixin, BaseEstimator):
    """Base class: ``fit`` learns nothing unless overridden, ``transform`` maps a log to a log."""

    def fit(self, X, y=None):
        return self

    def set_output(self, *, transform=None):  # the output is an AlarmLog, not an array
        return self


class ChatterFilter(_LogTransformer):
    """Remove chattering annunciations.

    ``method="runlength"`` (thesis, app. 9.3): for every alarm whose (modified)
    chatter index exceeds ``cutoff``, a run-length limit :math:`r^*` is chosen
    so that the run lengths at or above it contribute less than ``cutoff`` to
    the index, and the first activation of every pair separated by less than
    :math:`r^*` is removed. ``method="merge"``: activations of the same alarm
    closer than ``merge_gap`` seconds are merged into one annunciation (the
    effect of an off-delay timer).

    Parameters
    ----------
    method : {"runlength", "merge"}
    tau : float, optional
        Run lengths longer than ``tau`` seconds are ignored (modified index).
    cutoff : float
        Chatter-index limit (0.05 = three alarms a minute).
    min_count : int
        Alarms with fewer activations are left untouched.
    merge_gap : float
        Seconds, for ``method="merge"``.

    Attributes
    ----------
    thresholds_ : dict
        Run-length limit (s) of each treated alarm.
    """

    def __init__(self, method: str = "runlength", tau: float | None = 1200.0, cutoff: float = 0.05,
                 min_count: int = 10, merge_gap: float = 60.0):
        self.method = method
        self.tau = tau
        self.cutoff = cutoff
        self.min_count = min_count
        self.merge_gap = merge_gap

    def fit(self, X: AlarmLog, y=None):
        from .kpi import chatter_index, run_lengths

        self.thresholds_ = {}
        if self.method != "runlength":
            return self
        ci = chatter_index(X, tau=self.tau, min_count=self.min_count)
        rl = run_lengths(X)
        for a, psi in ci.items():
            if psi < self.cutoff:
                continue
            r = np.maximum(np.ceil(rl[a]), 1.0)
            if self.tau is not None:
                r = r[r <= self.tau]
            if len(r) == 0:
                continue
            vals, cnt = np.unique(r, return_counts=True)
            contrib = cnt / cnt.sum() / vals  # P_r / r
            # sum from the longest run length downwards until the cutoff is reached
            acc = np.cumsum(contrib[::-1])[::-1]
            ok = np.flatnonzero(acc <= self.cutoff)
            self.thresholds_[a] = float(vals[ok[0]]) if len(ok) else float(vals[-1]) + 1.0
        return self

    def transform(self, X: AlarmLog) -> AlarmLog:
        if self.method == "merge":
            return _merge_close(X, self.merge_gap)
        df = X.to_frame()
        drop = np.zeros(len(df), dtype=bool)
        is_alarm = df["kind"].isin(["alarm", "warning"]).to_numpy()
        for a, thr in getattr(self, "thresholds_", {}).items():
            idx = np.flatnonzero((df["alarm"] == a).to_numpy() & is_alarm)
            if len(idx) < 2:
                continue
            t = df["start"].to_numpy()[idx]
            r = (np.diff(t) / np.timedelta64(1, "s")).astype(float)
            drop[idx[:-1][np.ceil(r) < thr]] = True
        return X.drop(drop)


def _merge_close(log: AlarmLog, gap: float) -> AlarmLog:
    df = log.to_frame()
    alarms = df[df["kind"].isin(["alarm", "warning"])].sort_values(["alarm", "start"])
    others = df[~df["kind"].isin(["alarm", "warning"])]
    out = []
    g = pd.Timedelta(seconds=gap)
    for _, grp in alarms.groupby("alarm", sort=False):
        cur = None
        for _, r in grp.iterrows():
            end = r["end"] if pd.notna(r["end"]) else r["start"]
            if cur is not None and r["start"] - cur["_e"] <= g:
                cur["_e"] = max(cur["_e"], end)
                cur["end"] = cur["_e"]
                cur["merged"] = cur.get("merged", 1) + 1
            else:
                if cur is not None:
                    out.append(cur)
                cur = r.to_dict()
                cur["_e"] = end
                cur["merged"] = 1
        if cur is not None:
            out.append(cur)
    res = pd.DataFrame(out).drop(columns=["_e"]) if out else alarms.assign(merged=1)
    return AlarmLog(pd.concat([res, others], ignore_index=True))


def _replay(log: AlarmLog, on: float, off: float) -> AlarmLog:
    """On- and off-delay together: the off-delay can only hold an alarm that the on-delay has raised."""
    df = log.to_frame()
    is_alarm = df["kind"].isin(["alarm", "warning"])
    t_on, t_off = pd.Timedelta(seconds=on), pd.Timedelta(seconds=off)
    out = []
    for _, grp in df[is_alarm].sort_values(["alarm", "start"]).groupby("alarm", sort=False):
        cur = last = None  # the raised alarm and the end of its last signal
        for r in grp.to_dict("records"):
            known = pd.notna(r["end"])
            if cur is not None and r["start"] - last <= t_off:
                end = r["end"] if known else r["start"]
                cur["end"] = max(last, end) if known else r["end"]
                cur["merged"] += 1
                last = max(last, end)
            elif not known or r["end"] - r["start"] >= t_on:
                cur = {**r, "start": r["start"] + t_on, "merged": 1}
                out.append(cur)
                last = r["end"] if known else r["start"]
            else:
                cur = None
    res = pd.DataFrame(out) if out else df[is_alarm].iloc[:0].assign(merged=1)
    return AlarmLog(pd.concat([res, df[~is_alarm]], ignore_index=True))


class DurationFilter(_LogTransformer):
    """Drop fleeting and long-standing annunciations (thesis, ch. 5).

    Parameters
    ----------
    min_duration : float
        Seconds; shorter annunciations are dropped (default 10 s: an alarm that
        clears before the operator can react is not informative).
    max_duration : time-like, optional
        Longer annunciations are dropped (default 2 h: standing alarms that
        the operators ignore or shelve).
    keep_unknown : bool
        Keep annunciations without an end time.
    """

    def __init__(self, min_duration: float = 10.0, max_duration="2h", keep_unknown: bool = True):
        self.min_duration = min_duration
        self.max_duration = max_duration
        self.keep_unknown = keep_unknown

    def transform(self, X: AlarmLog) -> AlarmLog:
        df = X.to_frame()
        d = X.durations().to_numpy()
        alarm = df["kind"].isin(["alarm", "warning"]).to_numpy()
        bad = np.zeros(len(df), dtype=bool)
        known = ~np.isnan(d)
        if self.min_duration is not None:
            bad |= known & (d < self.min_duration)
        if self.max_duration is not None:
            bad |= known & (d > to_timedelta(self.max_duration).total_seconds())
        if not self.keep_unknown:
            bad |= ~known
        return X.drop(bad & alarm)


class DelayTimerFilter(_LogTransformer):
    """Apply on- and off-delay timers to a recorded log (what-if analysis).

    An on-delay of :math:`T_\\text{on}` seconds suppresses annunciations
    shorter than :math:`T_\\text{on}` and delays the others; an off-delay of
    :math:`T_\\text{off}` merges an annunciation with the next one of the same
    alarm when it returns within :math:`T_\\text{off}`. With both timers the
    off-delay can only hold an alarm that the on-delay has already raised, as
    in the control system: a train of pulses that are all shorter than
    :math:`T_\\text{on}` never raises the alarm. The result estimates the log
    that the delay-timers would have produced, without process data.

    The ``end`` of an annunciation is the end of its last signal; the alarm
    would stay on the operator's list for :math:`T_\\text{off}` longer.
    """

    def __init__(self, on_delay: float = 0.0, off_delay: float = 0.0, alarms=None):
        self.on_delay = on_delay
        self.off_delay = off_delay
        self.alarms = alarms

    def transform(self, X: AlarmLog) -> AlarmLog:
        target = X if self.alarms is None else X.filter(alarms=self.alarms)
        rest = None if self.alarms is None else X.filter(exclude_alarms=self.alarms)
        if self.on_delay > 0 and self.off_delay > 0:
            out = _replay(target, self.on_delay, self.off_delay)
        elif self.off_delay > 0:
            out = _merge_close(target, self.off_delay)
        elif self.on_delay <= 0:
            out = target
        else:
            df = target.to_frame()
            d = target.durations().to_numpy()
            alarm = df["kind"].isin(["alarm", "warning"]).to_numpy()
            drop = alarm & ~np.isnan(d) & (d < self.on_delay)
            df.loc[alarm, "start"] = df.loc[alarm, "start"] + pd.Timedelta(seconds=self.on_delay)
            out = AlarmLog(df[~drop])
        return out if rest is None else out.concat(rest)


class Deduplicator(_LogTransformer):
    """Remove repeated activations of the same alarm within ``window`` seconds."""

    def __init__(self, window: float = 60.0):
        self.window = window

    def transform(self, X: AlarmLog) -> AlarmLog:
        df = X.to_frame()
        last: dict = {}
        drop = np.zeros(len(df), dtype=bool)
        w = pd.Timedelta(seconds=self.window)
        for i, (a, t, k) in enumerate(zip(df["alarm"], df["start"], df["kind"])):
            if k not in ("alarm", "warning"):
                continue
            if a in last and t - last[a] <= w:
                drop[i] = True
            else:
                last[a] = t
        return X.drop(drop)


class TraceSegmenter(_LogTransformer):
    """Add a ``trace`` column: event chains separated by quiet periods longer than ``gap``."""

    def __init__(self, gap="60s", use_end: bool = True):
        self.gap = gap
        self.use_end = use_end

    def transform(self, X: AlarmLog) -> AlarmLog:
        df = X.to_frame()
        if len(df) == 0:
            return X.assign(trace=[])
        gap = to_timedelta(self.gap)
        starts = df["start"].to_numpy()
        ends = df["end"].fillna(df["start"]).to_numpy() if self.use_end else starts
        cover = np.maximum.accumulate(np.maximum(starts, ends))
        new = np.zeros(len(df), dtype=bool)
        new[0] = True
        new[1:] = starts[1:] > cover[:-1] + gap.to_timedelta64()
        return X.assign(trace=np.cumsum(new) - 1)


class FloodSegmenter(_LogTransformer):
    """Add a ``flood`` column with the index of the alarm flood (NaN outside floods)."""

    def __init__(self, threshold: int = 10, window="10min", end_threshold: int | None = None):
        self.threshold = threshold
        self.window = window
        self.end_threshold = end_threshold

    def transform(self, X: AlarmLog) -> AlarmLog:
        from .floods import detect_floods

        fl = detect_floods(X, threshold=self.threshold, window=self.window, end_threshold=self.end_threshold)
        df = X.to_frame()
        lab = np.full(len(df), np.nan)
        for i, f in fl.iterrows():
            m = ((df["start"] >= f["start"]) & (df["start"] <= f["end"])).to_numpy()
            lab[m] = i
        return X.assign(flood=lab)


# ------------------------------------------------------------------------- vectorizers
class BagOfAlarms(TransformerMixin, BaseEstimator):
    """Counts (or presence) of states in each episode — the "fingerprint" of a fault.

    Parameters
    ----------
    binary : bool
        Presence instead of counts.
    first_k : int, optional
        Use only the first ``k`` events of each episode (early diagnosis).
    normalize : bool
        Divide each row by its sum.
    min_count : int
        States occurring in fewer episodes are dropped.

    Examples
    --------
    >>> BagOfAlarms(binary=True).fit_transform([["a", "b", "a"], ["b", "c"]]).tolist()
    [[1, 1, 0], [0, 1, 1]]
    """

    def __init__(self, binary: bool = False, first_k: int | None = None, normalize: bool = False,
                 min_count: int = 1):
        self.binary = binary
        self.first_k = first_k
        self.normalize = normalize
        self.min_count = min_count

    def _seqs(self, X):
        seqs = as_sequences(X)
        return [s[: self.first_k] for s in seqs] if self.first_k else seqs

    def fit(self, X, y=None):
        df = Counter(a for s in self._seqs(X) for a in set(s))
        self.vocabulary_ = {a: i for i, a in enumerate(sorted(a for a, c in df.items() if c >= self.min_count))}
        self.feature_names_in_ = None
        return self

    def transform(self, X):
        seqs = self._seqs(X)
        M = np.zeros((len(seqs), len(self.vocabulary_)), dtype=int if not self.normalize else float)
        for i, s in enumerate(seqs):
            for a in s:
                j = self.vocabulary_.get(a)
                if j is not None:
                    M[i, j] = 1 if self.binary else M[i, j] + 1
        if self.normalize:
            M = M / np.maximum(M.sum(axis=1, keepdims=True), 1)
        return M

    def get_feature_names_out(self, input_features=None):
        return np.array(list(self.vocabulary_), dtype=object)


class SequenceVectorizer(TransformerMixin, BaseEstimator):
    """n-grams of consecutive states (order-aware fingerprint of an episode).

    >>> v = SequenceVectorizer(ngram_range=(2, 2)).fit([["a", "b", "c"]])
    >>> list(v.get_feature_names_out())
    ['a>b', 'b>c']
    """

    def __init__(self, ngram_range=(1, 2), binary: bool = True, min_count: int = 1, first_k: int | None = None):
        self.ngram_range = ngram_range
        self.binary = binary
        self.min_count = min_count
        self.first_k = first_k

    def _grams(self, s):
        lo, hi = self.ngram_range
        s = s[: self.first_k] if self.first_k else s
        return [">".join(s[i:i + n]) for n in range(lo, hi + 1) for i in range(len(s) - n + 1)]

    def fit(self, X, y=None):
        df = Counter(g for s in as_sequences(X) for g in set(self._grams(s)))
        self.vocabulary_ = {g: i for i, g in enumerate(sorted(g for g, c in df.items() if c >= self.min_count))}
        return self

    def transform(self, X):
        seqs = as_sequences(X)
        M = np.zeros((len(seqs), len(self.vocabulary_)), dtype=int)
        for i, s in enumerate(seqs):
            for g in self._grams(s):
                j = self.vocabulary_.get(g)
                if j is not None:
                    M[i, j] = 1 if self.binary else M[i, j] + 1
        return M

    def get_feature_names_out(self, input_features=None):
        return np.array(list(self.vocabulary_), dtype=object)


class FirstAlarmsEncoder(TransformerMixin, BaseEstimator):
    """One-hot encoding of the first ``k`` distinct states (first-out alarms) of each episode."""

    def __init__(self, k: int = 3):
        self.k = k

    def _first(self, s):
        out, seen = [], set()
        for a in s:
            if a not in seen:
                seen.add(a)
                out.append(a)
            if len(out) == self.k:
                break
        return out + [None] * (self.k - len(out))

    def fit(self, X, y=None):
        alph = sorted({a for s in as_sequences(X) for a in s})
        self.vocabulary_ = {a: i for i, a in enumerate(alph)}
        return self

    def transform(self, X):
        seqs = as_sequences(X)
        V = len(self.vocabulary_)
        M = np.zeros((len(seqs), self.k * V), dtype=int)
        for i, s in enumerate(seqs):
            for p, a in enumerate(self._first(s)):
                j = self.vocabulary_.get(a) if a is not None else None
                if j is not None:
                    M[i, p * V + j] = 1
        return M

    def get_feature_names_out(self, input_features=None):
        return np.array([f"pos{p}:{a}" for p in range(self.k) for a in self.vocabulary_], dtype=object)


class EpisodeFeatures(TransformerMixin, BaseEstimator):
    """Descriptive features of episodes: size, timing and alarm co-activation.

    Per episode: number of events, distinct states, duration, mean rate, mean
    gap; per state of the vocabulary: presence and first-activation offset
    (s, ``horizon`` when absent); optionally the presence of simultaneously
    active pairs (coactivation, needs end times; Manca & Fay 2021).
    """

    def __init__(self, coactivation: bool = False, max_states: int = 60, horizon: float = 3600.0):
        self.coactivation = coactivation
        self.max_states = max_states
        self.horizon = horizon

    def fit(self, X, y=None):
        cnt = Counter(a for e in as_episodes(X) for a in set(e.states))
        self.states_ = [a for a, _ in cnt.most_common(self.max_states)]
        self.pairs_ = [(a, b) for i, a in enumerate(self.states_) for b in self.states_[i + 1:]] if self.coactivation else []
        return self

    def transform(self, X):
        rows = []
        idx = {a: i for i, a in enumerate(self.states_)}
        pidx = {p: i for i, p in enumerate(self.pairs_)}
        for e in as_episodes(X):
            off = e.offsets()
            dur = max(e.duration, 1e-9)
            base = [len(e), len(set(e.states)), e.duration, len(e) / dur * 60.0,
                    float(np.mean(np.diff(off))) if len(off) > 1 else 0.0]
            pres = np.zeros(len(self.states_))
            first = np.full(len(self.states_), self.horizon)
            for a, t in zip(e.states, off):
                j = idx.get(a)
                if j is not None and pres[j] == 0:
                    pres[j] = 1
                    first[j] = min(t, self.horizon)
            co = np.zeros(len(self.pairs_))
            if self.pairs_ and e.ends is not None:
                ends = np.asarray((e.ends - e.times[0]).total_seconds(), dtype=float)
                ends = np.where(np.isnan(ends), off, ends)
                for i in range(len(e)):
                    for j in range(i + 1, len(e)):
                        if off[j] > ends[i]:
                            continue
                        p = (e.states[i], e.states[j]) if (e.states[i], e.states[j]) in pidx else (e.states[j], e.states[i])
                        k = pidx.get(p)
                        if k is not None:
                            co[k] = 1
            rows.append(np.concatenate([base, pres, first, co]))
        return np.array(rows, dtype=float)

    def get_feature_names_out(self, input_features=None):
        names = ["n_events", "n_states", "duration_s", "rate_per_min", "mean_gap_s"]
        names += [f"has:{a}" for a in self.states_] + [f"first:{a}" for a in self.states_]
        names += [f"co:{a}&{b}" for a, b in self.pairs_]
        return np.array(names, dtype=object)


# --------------------------------------------------------------------- process-data windows
class MaxMinWindowFeatures(TransformerMixin, BaseEstimator):
    """Rolling maxima and minima of process variables (thesis, ch. 3).

    The decision tree that places informative alarm limits is trained on the
    extrema of the variables after the faults; online, the extrema over a
    sliding window of the same length feed the tree. ``transform`` returns
    ``[max(x_1..x_m), min(x_1..x_m)]`` over the trailing ``window`` samples.
    """

    def __init__(self, window: int = 60):
        self.window = window

    def fit(self, X, y=None):
        X = pd.DataFrame(X)
        self.feature_names_in_ = np.array([str(c) for c in X.columns], dtype=object)
        return self

    def transform(self, X):
        Xd = pd.DataFrame(np.asarray(X, dtype=float))
        mx = Xd.rolling(self.window, min_periods=1).max().to_numpy()
        mn = Xd.rolling(self.window, min_periods=1).min().to_numpy()
        return np.hstack([mx, mn])

    def get_feature_names_out(self, input_features=None):
        names = getattr(self, "feature_names_in_", None)
        if names is None:
            names = np.array([f"x{i}" for i in range(len(input_features or []))], dtype=object)
        return np.array([f"max({n})" for n in names] + [f"min({n})" for n in names], dtype=object)


class RollingFeatures(TransformerMixin, BaseEstimator):
    """Trailing-window statistics of process variables (mean, std, min, max, slope, last)."""

    def __init__(self, window: int = 60, stats=("last", "mean", "std", "min", "max", "slope")):
        self.window = window
        self.stats = stats

    def fit(self, X, y=None):
        X = pd.DataFrame(X)
        self.feature_names_in_ = np.array([str(c) for c in X.columns], dtype=object)
        return self

    def transform(self, X):
        Xd = pd.DataFrame(np.asarray(X, dtype=float))
        r = Xd.rolling(self.window, min_periods=1)
        parts = []
        for s in self.stats:
            if s == "last":
                parts.append(Xd.to_numpy())
            elif s == "slope":
                parts.append((Xd - Xd.shift(self.window - 1)).bfill().to_numpy() / max(self.window - 1, 1))
            elif s == "std":
                parts.append(r.std().fillna(0).to_numpy())
            else:
                parts.append(getattr(r, s)().to_numpy())
        return np.hstack(parts)

    def get_feature_names_out(self, input_features=None):
        return np.array([f"{s}({n})" for s in self.stats for n in self.feature_names_in_], dtype=object)


def extrema_dataset(X: pd.DataFrame, labels, *, horizon: int | None = None, normal_label=0,
                    normal_window: int = 120, normal_samples: int | None = None, random_state: int = 0):
    """Training set of the "max–min" alarm design (thesis, ch. 3).

    Every contiguous period with the same non-normal label (a fault
    occurrence) gives one sample: the maxima and minima of the variables from
    its start over ``horizon`` samples (default: the whole period). Normal
    operation gives samples of windows of ``normal_window`` samples.

    Returns
    -------
    S : DataFrame
        Columns ``max(x)`` and ``min(x)`` for every variable.
    y : ndarray
        The label of each sample.
    """
    X = pd.DataFrame(X)
    lab = np.asarray(labels)
    change = np.flatnonzero(np.diff(np.concatenate([[np.nan], lab.astype(float), [np.nan]])) != 0)
    rows, ys = [], []
    V = X.to_numpy(dtype=float)
    rng = np.random.default_rng(random_state)
    normal = []
    for s, e in zip(change[:-1], change[1:]):
        if lab[s] == normal_label:
            for k in range(s, e - normal_window, normal_window):
                normal.append((k, k + normal_window))
            continue
        e2 = e if horizon is None else min(e, s + horizon)
        seg = V[s:e2]
        rows.append(np.concatenate([seg.max(0), seg.min(0)]))
        ys.append(lab[s])
    n_norm = normal_samples if normal_samples is not None else max(len(rows) // max(len(set(ys)), 1), 1)
    if normal:
        pick = rng.choice(len(normal), size=min(n_norm, len(normal)), replace=False)
        for p in pick:
            s, e = normal[p]
            seg = V[s:e]
            rows.append(np.concatenate([seg.max(0), seg.min(0)]))
            ys.append(normal_label)
    cols = [f"max({c})" for c in X.columns] + [f"min({c})" for c in X.columns]
    return pd.DataFrame(rows, columns=cols), np.array(ys)
