"""Predicting alarms: next alarm, alarm progression, alarms from process data, LSTM models.

* :class:`NextAlarmPredictor` — variable-order Markov model of alarm
  sequences with back-off (a strong, transparent baseline);
* :class:`ProgressionPredictor` — parameter-free prediction of how an alarm
  sequence continues, by aligning the current sequence to a compressed
  library of past episodes (Bántay, Sas, Dörgő & Abonyi, I&ECR 2023);
* :class:`AlarmForecaster` — probability that an alarm will be raised within a
  horizon, from process data (predictive alarms, Varga et al. 2010);
* :class:`LSTMSequenceClassifier` — recurrent network with an embedding layer
  (Dörgő, Pigler & Abonyi, J. Chemometrics 2018), written in numpy, for fault
  isolation and next-event prediction; its embedding and activities can be
  analysed with :class:`~alarmkit.diagnosis.EmbeddingAnalysis`.
"""

from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin

from ._base import AccuracyScoreMixin
from .log import AlarmLog, as_sequences, to_timedelta
from .patterns import run_length_compress

__all__ = ["next_event_dataset", "NextAlarmPredictor", "ProgressionPredictor", "AlarmForecaster",
           "LSTMSequenceClassifier", "top_k_accuracy", "predict_sequence", "event_tree", "sequence_similarity",
           "sequence_metrics"]


def next_event_dataset(sequences, min_prefix: int = 1, max_prefix: int | None = None, dedupe: bool = False):
    """All (prefix, next state) pairs of a collection of sequences.

    >>> X, y = next_event_dataset([["a", "b", "c"]])
    >>> X, y
    ([['a'], ['a', 'b']], ['b', 'c'])
    """
    X, y = [], []
    for s in as_sequences(sequences):
        s = run_length_compress(s) if dedupe else s
        for i in range(min_prefix, len(s)):
            pre = s[:i] if max_prefix is None else s[max(0, i - max_prefix):i]
            X.append(list(pre))
            y.append(s[i])
    return X, y


def top_k_accuracy(model, X, y, k: int = 3, proba=None) -> float:
    """Share of cases whose true class is among the ``k`` most probable predictions.

    ``proba`` may pass precomputed ``model.predict_proba(X)``.
    """
    P = model.predict_proba(X) if proba is None else proba
    cls = list(model.classes_)
    idx = np.argsort(-P, axis=1)[:, :k]
    hits = [cls.index(t) in row if t in cls else False for t, row in zip(y, idx)]
    return float(np.mean(hits))


def predict_sequence(model, prefix, horizon: int = 5, stop=None) -> list[tuple[str, float]]:
    """Roll a next-event model forward: the most probable continuation of ``prefix``.

    ``model`` is any classifier of prefixes with ``predict_proba`` and
    ``classes_`` (:class:`NextAlarmPredictor`, :class:`ProgressionPredictor`,
    or :class:`LSTMSequenceClassifier` trained on (prefix, next event) pairs).
    At every step the most probable next event is appended to the sequence
    and the model is asked again, which turns a next-event model into a
    predictor of whole operation sequences (Dörgő & Abonyi, 2019).

    Returns the predicted events with the probability of each step; the
    prediction ends after ``horizon`` steps or at the event ``stop``.

    >>> m = NextAlarmPredictor(max_order=2).fit([["a", "b", "c", "d"]] * 3)
    >>> [e for e, _ in predict_sequence(m, ["a"], horizon=3)]
    ['b', 'c', 'd']
    """
    seq, out = list(prefix), []
    for _ in range(horizon):
        p = model.predict_proba([seq])[0]
        i = int(np.argmax(p))
        nxt = model.classes_[i]
        out.append((nxt, float(p[i])))
        if stop is not None and nxt == stop:
            break
        seq.append(nxt)
    return out


def event_tree(model, prefix, depth: int = 3, top: int = 3, min_probability: float = 0.05) -> pd.DataFrame:
    """Tree of the probable continuations of a sequence (Abonyi et al., Complexity 2021).

    Instead of a single predicted sequence, the output of a next-event model
    is read as a transition probability distribution: every event with a
    probability of at least ``min_probability`` (at most ``top`` per node)
    opens a branch, and the probability of a path is the product of the
    transition probabilities along it. Branches whose path probability falls
    below ``min_probability`` are not expanded. The tree shows the operator
    not only the most likely scenario but also the unlikely, possibly
    dangerous ones.

    Returns
    -------
    pandas.DataFrame
        One row per node: ``path`` (tuple of predicted events), ``event``,
        ``depth``, ``probability`` (of the transition), ``path_probability``,
        ``parent`` (path of the parent node), ``leaf``.

    >>> m = NextAlarmPredictor(max_order=1, backoff=0.0).fit([["a", "b", "c"]] * 3 + [["a", "d", "e"]])
    >>> t = event_tree(m, ["a"], depth=2, min_probability=0.1)
    >>> t[t["depth"] == 1][["event", "probability"]].values.tolist()
    [['b', 0.75], ['d', 0.25]]
    """
    rows, frontier = [], [((), 1.0)]
    for d in range(1, depth + 1):
        nxt_frontier = []
        for path, pp in frontier:
            p = model.predict_proba([list(prefix) + list(path)])[0]
            for i in np.argsort(-p)[:top]:
                if p[i] < min_probability:
                    continue
                child = path + (model.classes_[i],)
                rows.append({"path": child, "event": model.classes_[i], "depth": d, "probability": float(p[i]),
                             "path_probability": float(pp * p[i]), "parent": path})
                if pp * p[i] >= min_probability:
                    nxt_frontier.append((child, pp * p[i]))
        frontier = nxt_frontier
    out = pd.DataFrame(rows, columns=["path", "event", "depth", "probability", "path_probability", "parent"])
    parents = set(out["parent"])
    out["leaf"] = [pth not in parents for pth in out["path"]]
    return out


def sequence_similarity(predicted, actual) -> float:
    """Similarity of a predicted and an actual sequence: 1 − normalised edit distance.

    >>> sequence_similarity(["a", "b", "c"], ["a", "c"])
    0.6666666666666667
    """
    a, b = list(predicted), list(actual)
    if not a and not b:
        return 1.0
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return 1.0 - prev[-1] / max(len(a), len(b))


def sequence_metrics(predicted, actual) -> dict:
    """Scores of predicted against actual continuations (Abonyi et al., 2021).

    ``predicted`` and ``actual`` are lists of sequences. ``s1`` is the share
    of cases with at least one correctly predicted event, ``overlap`` the mean
    share of the actual events that were predicted (order ignored), and
    ``edit_similarity`` the mean of :func:`sequence_similarity`.

    >>> sequence_metrics([["a", "b"], ["x"]], [["a", "c"], ["y"]])
    {'s1': 0.5, 'overlap': 0.25, 'edit_similarity': 0.25}
    """
    s1, ov, ed = [], [], []
    for p, a in zip(predicted, actual):
        hit = set(p) & set(a)
        s1.append(bool(hit))
        ov.append(len(hit) / len(set(a)) if len(a) else 1.0)
        ed.append(sequence_similarity(p, a))
    return {"s1": float(np.mean(s1)), "overlap": float(np.mean(ov)), "edit_similarity": float(np.mean(ed))}


class NextAlarmPredictor(AccuracyScoreMixin, ClassifierMixin, BaseEstimator):
    """Variable-order Markov model of alarm sequences.

    The probability of the next state given the last :math:`n` states is the
    relative frequency observed in the training sequences; contexts that were
    not seen back off to shorter ones (interpolated, with weight
    ``backoff`` per order), down to the unigram distribution.

    Parameters
    ----------
    max_order : int
        Longest context.
    backoff : float
        Weight of the shorter context in the interpolation.
    dedupe : bool
        Remove immediate repetitions (chattering) before learning.

    Examples
    --------
    >>> m = NextAlarmPredictor(max_order=2).fit([["a", "b", "c"]] * 5 + [["a", "b", "d"]])
    >>> m.predict([["a", "b"]]).tolist()
    ['c']
    """

    def __init__(self, max_order: int = 3, backoff: float = 0.4, dedupe: bool = False):
        self.max_order = max_order
        self.backoff = backoff
        self.dedupe = dedupe

    def fit(self, X, y=None):
        """Fit on sequences (``y=None``) or on (prefix, next) pairs."""
        if y is None:
            seqs = as_sequences(X)
            X, y = next_event_dataset([run_length_compress(s) if self.dedupe else s for s in seqs])
        self.counts_ = defaultdict(Counter)
        for pre, nxt in zip(X, y):
            pre = list(pre)
            for n in range(0, self.max_order + 1):
                if n > len(pre):
                    break
                ctx = tuple(pre[len(pre) - n:]) if n else ()
                self.counts_[ctx][nxt] += 1
        self.classes_ = np.array(sorted(self.counts_[()]), dtype=object)
        self._cidx = {c: i for i, c in enumerate(self.classes_)}
        return self

    def _dist(self, pre) -> np.ndarray:
        pre = run_length_compress(list(pre)) if self.dedupe else list(pre)
        p = np.zeros(len(self.classes_))
        uni = self.counts_[()]
        tot = sum(uni.values())
        for c, v in uni.items():
            p[self._cidx[c]] = v / tot
        for n in range(1, self.max_order + 1):
            if n > len(pre):
                break
            cnt = self.counts_.get(tuple(pre[-n:]))
            if not cnt:
                continue
            q = np.zeros(len(self.classes_))
            tt = sum(cnt.values())
            for c, v in cnt.items():
                q[self._cidx[c]] = v / tt
            p = self.backoff * p + (1 - self.backoff) * q
        return p / p.sum()

    def predict_proba(self, X) -> np.ndarray:
        return np.vstack([self._dist(x) for x in X])

    def predict(self, X) -> np.ndarray:
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]

    def top(self, prefix, k: int = 3) -> list[tuple[str, float]]:
        """The ``k`` most probable next states after ``prefix``."""
        p = self._dist(prefix)
        idx = np.argsort(-p)[:k]
        return [(self.classes_[i], float(p[i])) for i in idx]


class ProgressionPredictor(AccuracyScoreMixin, ClassifierMixin, BaseEstimator):
    """Predict how an alarm sequence continues by alignment to past episodes.

    The past episodes are compressed (repetitions removed) and stored as a
    library. The running sequence is aligned to every library episode with a
    local alignment that must end at the last observed alarm; the alarms that
    followed the aligned position in the best-matching episodes are the
    predicted progression, weighted by the alignment scores (Bántay et al.,
    I&ECR 2023). There is no model to train and no parameter to tune beyond
    the alignment scores.

    The original method compresses the log with the MDL-based GoKrimp
    algorithm and aligns globally (Needleman–Wunsch); this implementation
    stores the distinct run-length compressed episodes and uses a local
    alignment anchored at the last observed alarm, which needs no external
    library and answers in milliseconds.

    Parameters
    ----------
    n_matches : int
        Number of best-matching episodes that vote.
    horizon : int
        Length of the predicted continuation.
    match, mismatch, gap : float
        Alignment scores.
    """

    def __init__(self, n_matches: int = 5, horizon: int = 5, match: float = 1.0, mismatch: float = -0.6,
                 gap: float = -0.4, max_prefix: int = 10):
        self.n_matches = n_matches
        self.horizon = horizon
        self.match = match
        self.mismatch = mismatch
        self.gap = gap
        self.max_prefix = max_prefix

    def fit(self, X, y=None):
        cnt = Counter(tuple(run_length_compress(s)) for s in as_sequences(X) if len(s) > 1)
        self.library_ = [list(s) for s in cnt]
        self.weights_ = np.array(list(cnt.values()), dtype=float)
        self.classes_ = np.array(sorted({a for s in self.library_ for a in s}), dtype=object)
        self._cidx = {c: i for i, c in enumerate(self.classes_)}
        self._index = defaultdict(list)
        for li, s in enumerate(self.library_):
            for a in set(s[:-1]):
                self._index[a].append(li)
        return self

    def _end_scores(self, prefix, lib) -> np.ndarray:
        """H[n, j]: best local-alignment score that ends with prefix[-1] at lib[j-1]."""
        b = np.array(lib, dtype=object)
        m = len(b)
        prev = np.zeros(m + 1)
        k = np.arange(m + 1, dtype=float)
        for a in prefix:
            s = np.where(b == a, self.match, self.mismatch)
            diag = prev[:-1] + s
            up = prev[1:] + self.gap
            tmp = np.concatenate([[0.0], np.maximum(0.0, np.maximum(diag, up))])
            cur = np.maximum(np.maximum.accumulate(tmp - self.gap * k) + self.gap * k, 0.0)
            prev = cur
        return prev

    def matches(self, prefix) -> list[tuple[float, int, int]]:
        """(score, library index, position after the aligned part), best first."""
        pre = run_length_compress(list(prefix))[-self.max_prefix:]
        out = []
        if not pre:
            return out
        for li in self._index.get(pre[-1], []):
            lib = self.library_[li]
            H = self._end_scores(pre, lib)
            # the alignment must use the last observed alarm: score at j where lib[j-1] == pre[-1]
            cand = [j for j in range(1, len(lib) + 1) if lib[j - 1] == pre[-1]] if pre else []
            if not cand:
                continue
            j = max(cand, key=lambda jj: H[jj])
            if H[j] > 0 and j < len(lib):
                out.append((float(H[j]) * (1 + np.log(self.weights_[li])), li, j))
        out.sort(key=lambda r: -r[0])
        return out[: self.n_matches]

    def continuation(self, prefix) -> pd.DataFrame:
        """Predicted progression: for each step ahead, the alarms with their weights."""
        rows = []
        for score, li, j in self.matches(prefix):
            for h, a in enumerate(self.library_[li][j: j + self.horizon]):
                rows.append({"step": h + 1, "alarm": a, "weight": score})
        if not rows:
            return pd.DataFrame(columns=["step", "alarm", "probability"])
        df = pd.DataFrame(rows).groupby(["step", "alarm"])["weight"].sum().reset_index()
        df["probability"] = df["weight"] / df.groupby("step")["weight"].transform("sum")
        return df.sort_values(["step", "probability"], ascending=[True, False])[["step", "alarm", "probability"]] \
            .reset_index(drop=True)

    def predict_proba(self, X) -> np.ndarray:
        P = np.zeros((len(X), len(self.classes_)))
        for i, pre in enumerate(X):
            for score, li, j in self.matches(pre):
                a = self.library_[li][j]
                P[i, self._cidx[a]] += score
            if P[i].sum() == 0:
                P[i] += 1.0
            P[i] /= P[i].sum()
        return P

    def predict(self, X) -> np.ndarray:
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]


class AlarmForecaster(BaseEstimator):
    """Probability that an alarm will be raised within a horizon, from process data.

    The target at time :math:`t` is 1 if one of ``alarms`` activates in
    :math:`(t, t+h]`; the features are trailing-window statistics of the
    process variables; any probabilistic scikit-learn classifier learns the
    mapping (default: gradient boosting). A high predicted risk before the
    alarm gives the operator time to act — or shows that the alarm limit could
    be moved to an earlier, more informative point.

    Parameters
    ----------
    alarms : list of str
    horizon : time-like
    window : int
        Samples of the trailing feature window.
    estimator : classifier, optional
    step : int
        Use every ``step``-th sample for training (subsampling).
    """

    def __init__(self, alarms=None, horizon="10min", window: int = 60, estimator=None, step: int = 6,
                 exclude_active: bool = True):
        self.alarms = alarms
        self.horizon = horizon
        self.window = window
        self.estimator = estimator
        self.step = step
        self.exclude_active = exclude_active

    def targets(self, X: pd.DataFrame, log: AlarmLog) -> tuple[np.ndarray, np.ndarray]:
        """Target (alarm within the horizon) and mask of samples where no target alarm is active."""
        lg = log.alarms_only() if self.alarms is None else log.filter(alarms=self.alarms)
        df = lg.to_frame()
        t = X.index.values
        h = to_timedelta(self.horizon).to_timedelta64()
        starts = np.sort(df["start"].to_numpy())
        nxt = np.searchsorted(starts, t, side="right")
        y = np.zeros(len(t), dtype=int)
        ok = nxt < len(starts)
        y[ok] = (starts[nxt[ok]] - t[ok] <= h).astype(int)
        active = np.zeros(len(t), dtype=bool)
        if self.exclude_active:
            ends = df["end"].fillna(df["start"]).to_numpy()
            for s, e in zip(df["start"].to_numpy(), ends):
                i0, i1 = np.searchsorted(t, s), np.searchsorted(t, e, side="right")
                active[i0:i1] = True
        return y, ~active

    def fit(self, X: pd.DataFrame, log: AlarmLog):
        from sklearn.base import clone
        from sklearn.ensemble import HistGradientBoostingClassifier

        from .preprocessing import RollingFeatures

        self.features_ = RollingFeatures(self.window, stats=("last", "mean", "std", "slope")).fit(X)
        F = self.features_.transform(X)
        y, ok = self.targets(X, log)
        idx = np.flatnonzero(ok)[:: self.step]
        self.estimator_ = clone(self.estimator) if self.estimator is not None else \
            HistGradientBoostingClassifier(max_iter=200, learning_rate=0.1, random_state=0)
        self.estimator_.fit(F[idx], y[idx])
        self.base_rate_ = float(y[idx].mean())
        return self

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        return self.estimator_.predict_proba(self.features_.transform(X))[:, 1]

    def risk(self, X: pd.DataFrame) -> pd.Series:
        return pd.Series(self.predict_proba(X), index=X.index, name="risk")

    def evaluate(self, X: pd.DataFrame, log: AlarmLog, threshold: float = 0.5) -> dict:
        """ROC AUC, precision/recall at ``threshold`` and the median warning time before the alarms."""
        from sklearn.metrics import precision_score, recall_score, roc_auc_score

        y, ok = self.targets(X, log)
        p = self.predict_proba(X)
        out = {"auc": float(roc_auc_score(y[ok], p[ok])) if len(set(y[ok])) > 1 else np.nan,
               "precision": float(precision_score(y[ok], p[ok] >= threshold, zero_division=0)),
               "recall": float(recall_score(y[ok], p[ok] >= threshold, zero_division=0))}
        lg = log.alarms_only() if self.alarms is None else log.filter(alarms=self.alarms)
        t = X.index
        warn = []
        risk = pd.Series(p >= threshold, index=t)
        for s in lg.to_frame()["start"]:
            before = risk[(t > s - to_timedelta(self.horizon)) & (t <= s)]
            if before.any():
                warn.append((s - before.index[np.argmax(before.to_numpy())]).total_seconds())
        out["median_warning_s"] = float(np.median(warn)) if warn else np.nan
        out["alarms_warned"] = len(warn) / max(len(lg), 1)
        return out


# ------------------------------------------------------------------------------- LSTM
def _sigmoid(x):
    return 0.5 * (1.0 + np.tanh(0.5 * x))


class LSTMSequenceClassifier(AccuracyScoreMixin, ClassifierMixin, BaseEstimator):
    """Embedding + LSTM + softmax classifier of alarm sequences, in numpy.

    The architecture of Dörgő, Pigler & Abonyi (2018): every state of the
    sequence is one-hot encoded and mapped by a linear embedding layer
    :math:`\\mathbf{x}_t=\\mathbf{W}\\mathbf{o}_t` into :math:`\\mathbb{R}^{n_e}`;
    an LSTM layer of :math:`n_U` units reads the sequence, and a softmax layer
    turns the last activity vector :math:`\\mathbf{h}_T` into class
    probabilities. Sequences are truncated to ``max_len`` states (``head``: the
    first states, for early fault isolation; ``tail``: the last states, for
    next-event prediction) and left-padded.

    Parameters
    ----------
    embedding_dim : int
    n_units : int
    max_len : int
    truncate : {"head", "tail"}
    epochs, batch_size, learning_rate, l2 : training (Adam)
    validation_fraction : float
        Hold-out share for early stopping (0 disables it).
    patience : int
    random_state : int

    Attributes
    ----------
    vocabulary_ : dict
        State → row of the embedding (0: padding, 1: unknown).
    embedding_ : ndarray of shape (n_states, embedding_dim)
        Embedding vectors of the known states (in ``states_`` order).
    states_ : list
    history_ : DataFrame
        Training and validation loss per epoch.

    Examples
    --------
    >>> from alarmkit.datasets import make_alarm_sequences
    >>> es = make_alarm_sequences(n_per_class=30, n_classes=3, random_state=0)
    >>> m = LSTMSequenceClassifier(epochs=40, random_state=0).fit(es[:70], es.labels[:70])
    >>> m.score(es[70:], es.labels[70:]) > 0.8
    True
    """

    def __init__(self, embedding_dim: int = 4, n_units: int = 16, max_len: int = 10, truncate: str = "head",
                 epochs: int = 60, batch_size: int = 32, learning_rate: float = 0.02, l2: float = 1e-4,
                 validation_fraction: float = 0.0, patience: int = 10, random_state: int | None = 0):
        self.embedding_dim = embedding_dim
        self.n_units = n_units
        self.max_len = max_len
        self.truncate = truncate
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.l2 = l2
        self.validation_fraction = validation_fraction
        self.patience = patience
        self.random_state = random_state

    # ---- encoding
    def _encode(self, X) -> np.ndarray:
        seqs = as_sequences(X)
        T = self.max_len
        M = np.zeros((len(seqs), T), dtype=int)
        for i, s in enumerate(seqs):
            s = s[:T] if self.truncate == "head" else s[-T:]
            ids = [self.vocabulary_.get(a, 1) for a in s]
            if ids:
                M[i, T - len(ids):] = ids
        return M

    # ---- network
    def _init(self, V, C, rng):
        ne, nu = self.embedding_dim, self.n_units
        p = {
            "E": rng.normal(0, 0.3, (V, ne)),
            "W": rng.normal(0, 1.0 / np.sqrt(nu + ne), (nu + ne, 4 * nu)),
            "b": np.zeros(4 * nu),
            "V": rng.normal(0, 1.0 / np.sqrt(nu), (nu, C)),
            "c": np.zeros(C),
        }
        p["b"][nu:2 * nu] = 1.0  # forget-gate bias
        p["E"][0] = 0.0
        return p

    def _forward(self, p, ids):
        B, T = ids.shape
        nu = self.n_units
        h = np.zeros((B, nu))
        c = np.zeros((B, nu))
        cache = []
        for t in range(T):
            x = p["E"][ids[:, t]]
            z = np.hstack([h, x])
            a = z @ p["W"] + p["b"]
            i = _sigmoid(a[:, :nu])
            f = _sigmoid(a[:, nu:2 * nu])
            o = _sigmoid(a[:, 2 * nu:3 * nu])
            g = np.tanh(a[:, 3 * nu:])
            c_new = f * c + i * g
            tc = np.tanh(c_new)
            h_new = o * tc
            cache.append((z, i, f, o, g, c, c_new, tc))
            h, c = h_new, c_new
        logits = h @ p["V"] + p["c"]
        return h, logits, cache

    def _loss_grad(self, p, ids, y):
        B = len(y)
        h, logits, cache = self._forward(p, ids)
        logits = logits - logits.max(1, keepdims=True)
        P = np.exp(logits)
        P /= P.sum(1, keepdims=True)
        loss = -np.mean(np.log(P[np.arange(B), y] + 1e-12))
        loss += 0.5 * self.l2 * sum(np.sum(p[k] ** 2) for k in ("W", "V", "E"))
        g = {k: np.zeros_like(v) for k, v in p.items()}
        dlog = P.copy()
        dlog[np.arange(B), y] -= 1
        dlog /= B
        g["V"] = h.T @ dlog + self.l2 * p["V"]
        g["c"] = dlog.sum(0)
        dh = dlog @ p["V"].T
        dc = np.zeros_like(dh)
        nu = self.n_units
        for t in range(len(cache) - 1, -1, -1):
            z, i, f, o, gg, c_prev, c_new, tc = cache[t]
            do = dh * tc
            dc = dc + dh * o * (1 - tc ** 2)
            di = dc * gg
            dg = dc * i
            df = dc * c_prev
            da = np.hstack([di * i * (1 - i), df * f * (1 - f), do * o * (1 - o), dg * (1 - gg ** 2)])
            g["W"] += z.T @ da
            g["b"] += da.sum(0)
            dz = da @ p["W"].T
            dh = dz[:, :nu]
            np.add.at(g["E"], ids[:, t], dz[:, nu:])
            dc = dc * f
        g["W"] += self.l2 * p["W"]
        g["E"] += self.l2 * p["E"]
        g["E"][0] = 0.0
        return loss, g

    def fit(self, X, y):
        seqs = as_sequences(X)
        y = np.asarray(y, dtype=object)
        self.classes_ = np.array(sorted(set(y.tolist()), key=str), dtype=object)
        cidx = {c: i for i, c in enumerate(self.classes_)}
        yi = np.array([cidx[v] for v in y])
        self.states_ = sorted({a for s in seqs for a in s})
        self.vocabulary_ = {a: i + 2 for i, a in enumerate(self.states_)}
        ids = self._encode(seqs)
        rng = np.random.default_rng(self.random_state)
        p = self._init(len(self.states_) + 2, len(self.classes_), rng)
        n = len(yi)
        perm = rng.permutation(n)
        n_val = int(self.validation_fraction * n)
        val, tr = perm[:n_val], perm[n_val:]
        m = {k: np.zeros_like(v) for k, v in p.items()}
        v = {k: np.zeros_like(v) for k, v in p.items()}
        b1, b2, eps = 0.9, 0.999, 1e-8
        step = 0
        hist = []
        best, best_p, wait = np.inf, None, 0
        for ep in range(self.epochs):
            order = rng.permutation(tr)
            tl = []
            for s0 in range(0, len(order), self.batch_size):
                bi = order[s0: s0 + self.batch_size]
                loss, g = self._loss_grad(p, ids[bi], yi[bi])
                tl.append(loss * len(bi))
                step += 1
                for k in p:
                    gk = np.clip(g[k], -5, 5)
                    m[k] = b1 * m[k] + (1 - b1) * gk
                    v[k] = b2 * v[k] + (1 - b2) * gk ** 2
                    mh = m[k] / (1 - b1 ** step)
                    vh = v[k] / (1 - b2 ** step)
                    p[k] -= self.learning_rate * mh / (np.sqrt(vh) + eps)
                p["E"][0] = 0.0
            rec = {"epoch": ep + 1, "loss": float(np.sum(tl) / max(len(tr), 1))}
            if n_val:
                vl, _ = self._loss_grad(p, ids[val], yi[val])
                rec["val_loss"] = float(vl)
                if vl < best - 1e-4:
                    best, best_p, wait = vl, {k: a.copy() for k, a in p.items()}, 0
                else:
                    wait += 1
                    if wait >= self.patience:
                        hist.append(rec)
                        break
            hist.append(rec)
        if best_p is not None:
            p = best_p
        self.params_ = p
        self.history_ = pd.DataFrame(hist)
        self.embedding_ = p["E"][2:].copy()
        return self

    def predict_proba(self, X) -> np.ndarray:
        _, logits, _ = self._forward(self.params_, self._encode(X))
        logits = logits - logits.max(1, keepdims=True)
        P = np.exp(logits)
        return P / P.sum(1, keepdims=True)

    def predict(self, X) -> np.ndarray:
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]

    def transform(self, X) -> np.ndarray:
        """Activities :math:`\\mathbf{h}_T` of the LSTM units (the matrix H of the thesis)."""
        h, _, _ = self._forward(self.params_, self._encode(X))
        return h

    def embedding_frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.embedding_, index=self.states_,
                            columns=[f"e{i + 1}" for i in range(self.embedding_dim)])
