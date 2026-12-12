"""Alarm floods: detection, alignment, similarity, clustering and classification.

An alarm flood (ISA-18.2) starts when more than ten alarms are annunciated in
ten minutes and ends when the rate falls below five per ten minutes. Recurring
floods have recurring root causes, so a library of past floods, compared by
sequence alignment, supports the operator during a new one: which situation
is this, how will it continue, what was done last time.
"""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from sklearn.base import BaseEstimator, ClassifierMixin, ClusterMixin

from ._base import AccuracyScoreMixin
from .log import AlarmLog, Episode, EpisodeSet, as_episodes, to_timedelta

__all__ = ["detect_floods", "flood_episodes", "smith_waterman", "align", "similarity_matrix",
           "FloodClusterer", "FloodClassifier", "EarlyFloodClassifier", "flood_itemsets", "consensus_pattern"]


def detect_floods(log: AlarmLog, threshold: int = 10, window="10min", end_threshold: int | None = None,
                  resolution="1min") -> pd.DataFrame:
    """Alarm floods of an alarm log (ISA-18.2 definition).

    Parameters
    ----------
    threshold : int
        A flood starts when the number of annunciations in the trailing
        ``window`` reaches ``threshold`` (10 per 10 minutes).
    end_threshold : int, optional
        The flood ends when the trailing count falls below this value
        (default ``threshold // 2``).
    resolution : time-like
        Grid on which the trailing count is evaluated.

    Returns
    -------
    pandas.DataFrame
        ``start`` (first alarm of the flood), ``end``, ``n_alarms``,
        ``n_unique``, ``peak`` (maximum trailing count), ``first_alarm``.
    """
    from .kpi import annunciated

    end_threshold = threshold // 2 if end_threshold is None else end_threshold
    a = annunciated(log).to_frame()
    cols = ["start", "end", "n_alarms", "n_unique", "peak", "first_alarm"]
    if len(a) < threshold:
        return pd.DataFrame(columns=cols)
    w, res = to_timedelta(window), to_timedelta(resolution)
    times = pd.DatetimeIndex(a["start"])
    grid = pd.date_range(times.min().floor(res), times.max().ceil(res) + w, freq=res)
    # trailing count over the window at each grid point
    idx_hi = np.searchsorted(times.values, grid.values, side="right")
    idx_lo = np.searchsorted(times.values, (grid - w).values, side="right")
    cnt = idx_hi - idx_lo
    on, rows = False, []
    for i, c in enumerate(cnt):
        if not on and c >= threshold:
            on, i_on = True, i
        elif on and c < end_threshold:
            on = False
            rows.append((i_on, i))
    if on:
        rows.append((i_on, len(cnt) - 1))
    out = []
    for i_on, i_off in rows:
        s = grid[i_on] - w
        e = grid[i_off]
        m = (a["start"] > s) & (a["start"] <= e)
        sub = a[m]
        if len(sub) == 0:
            continue
        out.append({"start": sub["start"].min(), "end": max(sub["start"].max(), sub["end"].max())
                    if sub["end"].notna().any() else sub["start"].max(),
                    "n_alarms": len(sub), "n_unique": sub["alarm"].nunique(), "peak": int(cnt[i_on:i_off + 1].max()),
                    "first_alarm": sub["alarm"].iloc[0]})
    df = pd.DataFrame(out, columns=cols)
    # merge overlapping floods
    if len(df) > 1:
        merged = [df.iloc[0].to_dict()]
        for _, r in df.iloc[1:].iterrows():
            if r["start"] <= merged[-1]["end"]:
                m = merged[-1]
                m["end"] = max(m["end"], r["end"])
                m["n_alarms"] += r["n_alarms"]
                m["peak"] = max(m["peak"], r["peak"])
            else:
                merged.append(r.to_dict())
        df = pd.DataFrame(merged, columns=cols)
    return df.reset_index(drop=True)


def flood_episodes(log: AlarmLog, floods: pd.DataFrame | None = None, label: str | None = None,
                   unique: bool = False, **kw) -> EpisodeSet:
    """The annunciations of each flood as an :class:`EpisodeSet`.

    Parameters
    ----------
    floods : DataFrame, optional
        Output of :func:`detect_floods` (computed with ``**kw`` when missing).
    label : str, optional
        Column whose most frequent non-normal value labels the flood (e.g.
        ``"fault"``); normal values (0, "normal") are ignored when others exist.
    unique : bool
        Keep only the first activation of every alarm in a flood.
    """
    from .kpi import annunciated

    floods = detect_floods(log, **kw) if floods is None else floods
    a = annunciated(log).to_frame()
    eps = []
    for i, f in floods.iterrows():
        sub = a[(a["start"] >= f["start"]) & (a["start"] <= f["end"])]
        lab = None
        if label is not None and label in sub:
            vals = sub[label].dropna()
            ab = vals[~vals.isin([0, "0", "normal", "Normal operation"])]
            lab = (ab if len(ab) else vals).mode().iloc[0] if len(vals) else None
        ep = Episode(sub["alarm"].tolist(), pd.DatetimeIndex(sub["start"]), pd.DatetimeIndex(sub["end"]), lab,
                     {"flood": i})
        eps.append(ep.unique() if unique else ep)
    return EpisodeSet(eps)


# ----------------------------------------------------------------------------- alignment
def smith_waterman(a, b, *, match: float = 1.0, mismatch: float = -0.6, gap: float = -0.4,
                   ta=None, tb=None, time_scale: float | None = None) -> float:
    """Local alignment score of two alarm sequences.

    With time stamps (``ta``, ``tb``: seconds from the start of each flood)
    and ``time_scale`` the match score is weighted by
    :math:`\\exp(-\\lvert t_i-t_j\\rvert/\\text{time\\_scale})`, so that the same
    alarm annunciated at a similar stage of the two floods matches better (the
    time-distance idea of Cheng, Izadi and Chen, 2013).

    >>> smith_waterman(list("abcd"), list("xbcdy"))
    3.0
    """
    a, b = list(a), list(b)
    if not a or not b:
        return 0.0
    n, m = len(a), len(b)
    bb = np.array(b, dtype=object)
    tb = None if tb is None else np.asarray(tb, dtype=float)
    prev = np.zeros(m + 1)
    best = 0.0
    k = np.arange(m + 1, dtype=float)
    for i in range(n):
        eq = (bb == a[i])
        if time_scale is not None and ta is not None and tb is not None:
            w = np.exp(-np.abs(tb - float(ta[i])) / time_scale)
            s = np.where(eq, match * w, mismatch)
        else:
            s = np.where(eq, match, mismatch)
        diag = prev[:-1] + s
        up = prev[1:] + gap
        tmp = np.concatenate([[0.0], np.maximum(0.0, np.maximum(diag, up))])
        # left gaps: H[j] = max_{k<=j} tmp[k] + gap*(j-k)
        cur = np.maximum.accumulate(tmp - gap * k) + gap * k
        cur = np.maximum(cur, 0.0)
        best = max(best, float(cur.max()))
        prev = cur
    return round(best, 10)


def align(a, b, *, match: float = 1.0, mismatch: float = -0.6, gap: float = -0.4):
    """Local alignment with traceback.

    Returns
    -------
    score : float
    pairs : list of (i, j)
        Aligned positions (``None`` for a gap) in order.

    >>> s, p = align(list("abcd"), list("xbcdy"))
    >>> s, p
    (3.0, [(1, 1), (2, 2), (3, 3)])
    """
    a, b = list(a), list(b)
    n, m = len(a), len(b)
    H = np.zeros((n + 1, m + 1))
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            s = match if a[i - 1] == b[j - 1] else mismatch
            H[i, j] = max(0.0, H[i - 1, j - 1] + s, H[i - 1, j] + gap, H[i, j - 1] + gap)
    i, j = (int(v) for v in np.unravel_index(int(np.argmax(H)), H.shape))
    score = round(float(H[i, j]), 10)
    pairs = []
    while i > 0 and j > 0 and H[i, j] > 0:
        s = match if a[i - 1] == b[j - 1] else mismatch
        if np.isclose(H[i, j], H[i - 1, j - 1] + s):
            pairs.append((i - 1, j - 1))
            i, j = i - 1, j - 1
        elif np.isclose(H[i, j], H[i - 1, j] + gap):
            pairs.append((i - 1, None))
            i -= 1
        else:
            pairs.append((None, j - 1))
            j -= 1
    return score, pairs[::-1]


def _offsets(e: Episode):
    return e.offsets()


def _pair_similarity(e1: Episode, e2: Episode, method: str, time_scale: float, max_len: int | None, **sw) -> float:
    a, b = e1.states, e2.states
    if max_len:
        a, b = a[:max_len], b[:max_len]
    if method == "jaccard":
        A, B = set(a), set(b)
        return len(A & B) / len(A | B) if (A | B) else 1.0
    if method in ("sw", "tsw"):
        kw = {}
        if method == "tsw":
            kw = dict(ta=_offsets(e1)[:len(a)], tb=_offsets(e2)[:len(b)], time_scale=time_scale)
        s = smith_waterman(a, b, **sw, **kw)
        mt = sw.get("match", 1.0)
        return s / (mt * min(len(a), len(b))) if min(len(a), len(b)) else 0.0
    raise ValueError("method must be 'sw', 'tsw', 'jaccard' or 'tfidf'")


def similarity_matrix(X, Y=None, *, method: str = "sw", time_scale: float = 300.0, max_len: int | None = 60,
                      **sw) -> np.ndarray:
    """Pairwise similarity of floods (or any episodes) in :math:`[0,1]`.

    ``method``: ``"sw"`` (Smith–Waterman score normalised by the shorter
    sequence), ``"tsw"`` (time-weighted Smith–Waterman), ``"jaccard"`` (sets
    of alarms) or ``"tfidf"`` (cosine similarity of the alarm counts weighted
    by inverse flood frequency, so that alarms present in every flood count
    little; Ahmed et al., 2013). ``max_len`` truncates long floods to their
    first alarms, which carry most of the information about the root cause.
    """
    E = as_episodes(X)
    F = E if Y is None else as_episodes(Y)
    if method == "tfidf":
        cut = (lambda q: q[:max_len]) if max_len else (lambda q: q)
        ref = [cut(e.states) for e in F]
        vocab = {a: i for i, a in enumerate(sorted({a for q in ref for a in q}, key=str))}
        dfreq = np.zeros(len(vocab))
        for q in ref:
            for a in set(q):
                dfreq[vocab[a]] += 1
        idf = np.log((1 + len(ref)) / (1 + dfreq)) + 1.0

        def vec(seqs):
            M = np.zeros((len(seqs), len(vocab)))
            for i, q in enumerate(seqs):
                for a in q:
                    if a in vocab:
                        M[i, vocab[a]] += 1
            M *= idf
            nrm = np.linalg.norm(M, axis=1, keepdims=True)
            return M / np.where(nrm > 0, nrm, 1.0)

        VF = vec(ref)
        VE = VF if Y is None else vec([cut(e.states) for e in E])
        return np.clip(VE @ VF.T, 0.0, 1.0)
    S = np.zeros((len(E), len(F)))
    if Y is None:
        for i in range(len(E)):
            S[i, i] = 1.0
        for i, j in combinations(range(len(E)), 2):
            S[i, j] = S[j, i] = _pair_similarity(E[i], E[j], method, time_scale, max_len, **sw)
    else:
        for i in range(len(E)):
            for j in range(len(F)):
                S[i, j] = _pair_similarity(E[i], F[j], method, time_scale, max_len, **sw)
    return S


def consensus_pattern(episodes, min_fraction: float = 0.5) -> list[str]:
    """Alarms that a group of floods share, in their typical order.

    Every member is aligned to the medoid (the member most similar to the
    others); positions of the medoid that are matched in at least
    ``min_fraction`` of the members form the pattern.
    """
    E = as_episodes(episodes)
    if not E:
        return []
    S = similarity_matrix(E, method="sw")
    med = int(np.argmax(S.sum(axis=1)))
    base = E[med].states
    hits = np.zeros(len(base))
    for e in E:
        _, pairs = align(base, e.states)
        for i, j in pairs:
            if i is not None and j is not None and base[i] == e.states[j]:
                hits[i] += 1
    return [s for s, h in zip(base, hits) if h >= min_fraction * len(E)]


class FloodClusterer(ClusterMixin, BaseEstimator):
    """Hierarchical clustering of floods on alignment similarity.

    Parameters
    ----------
    method : {"sw", "tsw", "jaccard"}
        Similarity measure (see :func:`similarity_matrix`).
    n_clusters : int, optional
        Number of clusters; otherwise ``distance_threshold`` cuts the tree.
    distance_threshold : float
        Cut height on the distance :math:`1-\\text{similarity}`.
    linkage : str
        Linkage of :func:`scipy.cluster.hierarchy.linkage`.

    Attributes
    ----------
    labels_ : ndarray
    similarity_ : ndarray
    linkage_ : ndarray
    patterns_ : dict
        Consensus pattern of each cluster.
    """

    def __init__(self, method: str = "sw", n_clusters: int | None = None, distance_threshold: float = 0.6,
                 linkage: str = "average", time_scale: float = 300.0, max_len: int | None = 60):
        self.method = method
        self.n_clusters = n_clusters
        self.distance_threshold = distance_threshold
        self.linkage = linkage
        self.time_scale = time_scale
        self.max_len = max_len

    def fit(self, X, y=None):
        E = as_episodes(X)
        self.similarity_ = similarity_matrix(E, method=self.method, time_scale=self.time_scale, max_len=self.max_len)
        D = np.clip(1.0 - self.similarity_, 0, None)
        np.fill_diagonal(D, 0.0)
        if len(E) < 2:
            self.labels_ = np.zeros(len(E), dtype=int)
            self.linkage_ = None
        else:
            self.linkage_ = linkage(squareform(D, checks=False), method=self.linkage)
            if self.n_clusters is not None:
                self.labels_ = fcluster(self.linkage_, self.n_clusters, criterion="maxclust") - 1
            else:
                self.labels_ = fcluster(self.linkage_, self.distance_threshold, criterion="distance") - 1
        self.patterns_ = {int(c): consensus_pattern([E[i] for i in np.flatnonzero(self.labels_ == c)])
                          for c in np.unique(self.labels_)}
        return self


class FloodClassifier(AccuracyScoreMixin, ClassifierMixin, BaseEstimator):
    """Nearest-neighbour flood classifier with an "unknown" option (open-set).

    A new flood gets the label of the most similar historical floods. When the
    best similarity is below ``unknown_threshold`` the flood is reported as
    ``"unknown"``, so that a new situation is not forced into a known class
    (the open-set problem of Manca & Fay, 2024).

    Parameters
    ----------
    method : {"sw", "tsw", "jaccard"}
    n_neighbors : int
    unknown_threshold : float, optional
    time_scale, max_len : see :func:`similarity_matrix`

    Examples
    --------
    >>> from alarmkit.datasets import make_alarm_sequences
    >>> es = make_alarm_sequences(n_per_class=20, random_state=1)
    >>> clf = FloodClassifier().fit(es[:80], es.labels[:80])
    >>> clf.score(es[80:], es.labels[80:]) > 0.8
    True
    """

    def __init__(self, method: str = "sw", n_neighbors: int = 3, unknown_threshold: float | None = None,
                 time_scale: float = 300.0, max_len: int | None = 60):
        self.method = method
        self.n_neighbors = n_neighbors
        self.unknown_threshold = unknown_threshold
        self.time_scale = time_scale
        self.max_len = max_len

    def fit(self, X, y):
        self.episodes_ = as_episodes(X)
        self.y_ = np.asarray(y, dtype=object)
        self.classes_ = np.array(sorted(set(self.y_.tolist()), key=str), dtype=object)
        return self

    def _sim(self, X):
        return similarity_matrix(as_episodes(X), self.episodes_, method=self.method, time_scale=self.time_scale,
                                 max_len=self.max_len)

    def predict_proba(self, X) -> np.ndarray:
        S = self._sim(X)
        k = min(self.n_neighbors, S.shape[1])
        P = np.zeros((S.shape[0], len(self.classes_)))
        cidx = {c: i for i, c in enumerate(self.classes_)}
        for i in range(S.shape[0]):
            nn = np.argsort(-S[i])[:k]
            for j in nn:
                P[i, cidx[self.y_[j]]] += S[i, j] + 1e-9
            P[i] /= P[i].sum()
        self.last_similarity_ = S.max(axis=1)
        return P

    def predict(self, X) -> np.ndarray:
        P = self.predict_proba(X)
        pred = self.classes_[np.argmax(P, axis=1)].astype(object)
        if self.unknown_threshold is not None:
            pred[self.last_similarity_ < self.unknown_threshold] = "unknown"
        return pred

    def kneighbors(self, X, n_neighbors: int = 3):
        """Indices and similarities of the most similar historical floods."""
        S = self._sim(X)
        idx = np.argsort(-S, axis=1)[:, :n_neighbors]
        return idx, np.take_along_axis(S, idx, axis=1)


class EarlyFloodClassifier(BaseEstimator):
    """Classify a flood while it is still developing.

    Wraps a fitted-on-full-floods classifier and applies it to the prefix of a
    flood seen up to a time (expanding windows, as in early time-series
    classification).

    Parameters
    ----------
    classifier : estimator
        Any classifier that accepts episodes (default :class:`FloodClassifier`).
    """

    def __init__(self, classifier=None):
        self.classifier = classifier

    def fit(self, X, y):
        from sklearn.base import clone

        self.classifier_ = clone(self.classifier) if self.classifier is not None else FloodClassifier()
        self.classifier_.fit(X, y)
        return self

    def predict_at(self, X, seconds=None, n_alarms=None) -> np.ndarray:
        E = as_episodes(X)
        if seconds is not None:
            E = [e.until(seconds) for e in E]
        elif n_alarms is not None:
            E = [e.head(n_alarms) for e in E]
        return self.classifier_.predict(EpisodeSet(E))

    def accuracy_curve(self, X, y, seconds=None, n_alarms=None) -> pd.DataFrame:
        """Accuracy as a function of the observed time (or number of alarms)."""
        y = np.asarray(y, dtype=object)
        rows = []
        if seconds is not None:
            for s in seconds:
                rows.append({"seconds": s, "accuracy": float(np.mean(self.predict_at(X, seconds=s) == y))})
        else:
            for k in n_alarms:
                rows.append({"n_alarms": k, "accuracy": float(np.mean(self.predict_at(X, n_alarms=k) == y))})
        return pd.DataFrame(rows)


def flood_itemsets(episodes, min_support: float = 0.2, max_size: int = 4) -> pd.DataFrame:
    """Frequent sets of alarms that annunciate together in floods (Apriori).

    Order is ignored, as in the itemset mining of Hu, Chen and Shah (2018):
    the result shows the groups of alarms that a single root cause tends to
    raise.

    Returns
    -------
    DataFrame with ``itemset`` (tuple), ``size``, ``support`` (fraction of floods).
    """
    sets = [frozenset(e.states) for e in as_episodes(episodes)]
    n = len(sets)
    if n == 0:
        return pd.DataFrame(columns=["itemset", "size", "support"])
    counts: dict = {}
    for s in sets:
        for a in s:
            counts[frozenset([a])] = counts.get(frozenset([a]), 0) + 1
    freq = {k: v for k, v in counts.items() if v / n >= min_support}
    out = dict(freq)
    k = 1
    while freq and k < max_size:
        items = sorted({a for f in freq for a in f})
        cands = set()
        keys = list(freq)
        for i in range(len(keys)):
            for j in range(i + 1, len(keys)):
                u = keys[i] | keys[j]
                if len(u) == k + 1 and all(frozenset(u - {x}) in freq for x in u):
                    cands.add(u)
        freq = {}
        for c in cands:
            v = sum(1 for s in sets if c <= s)
            if v / n >= min_support:
                freq[c] = v
        out.update(freq)
        k += 1
        del items
    rows = [{"itemset": tuple(sorted(k_)), "size": len(k_), "support": v / n} for k_, v in out.items()]
    return pd.DataFrame(rows).sort_values(["size", "support"], ascending=[False, False]).reset_index(drop=True)
