"""Correlated and redundant alarms.

Alarms that annunciate together are candidates for grouping, for designed
suppression or for removal. The similarity of two alarms is measured on their
binary activation (or active-state) sequences; occurrence delays are taken
into account by dilating the sequences or by lagged correlation (Yang et al.,
2013; Hu et al., 2015). The ordered similarity matrix is the *alarm
similarity colour map* (ASCM) of Kondaveeti et al. (2012).
"""

from __future__ import annotations

from collections import Counter

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, leaves_list, linkage
from scipy.spatial.distance import squareform
from sklearn.base import BaseEstimator, ClusterMixin

from .log import AlarmLog, as_sequences

__all__ = ["binary_similarity", "alarm_similarity", "lagged_correlation", "correlation_delays", "ascm_order",
           "AlarmClusterer", "redundant_pairs", "first_out_alarms", "SIMILARITY_MEASURES", "AlarmEmbedding"]

SIMILARITY_MEASURES = ("jaccard", "sorgenfrei", "ochiai", "dice", "kulczynski", "russell_rao", "phi")


def binary_similarity(B, method: str = "jaccard") -> pd.DataFrame:
    """Pairwise similarity of the columns of a binary matrix.

    With :math:`a` the number of rows where both are 1, :math:`b`, :math:`c`
    where only one of them, :math:`d` where none:

    * ``jaccard`` :math:`a/(a+b+c)`
    * ``sorgenfrei`` :math:`a^2/((a+b)(a+c))` (best of 22 measures in Yang et al. 2013)
    * ``ochiai`` (cosine) :math:`a/\\sqrt{(a+b)(a+c)}`
    * ``dice`` :math:`2a/(2a+b+c)`
    * ``kulczynski`` :math:`\\tfrac12(a/(a+b)+a/(a+c))`
    * ``russell_rao`` :math:`a/n`
    * ``phi`` Pearson correlation of the binary columns

    >>> import pandas as pd
    >>> B = pd.DataFrame({"x": [1, 1, 0, 0], "y": [1, 0, 0, 0]})
    >>> float(binary_similarity(B, "jaccard").loc["x", "y"]), float(binary_similarity(B, "sorgenfrei").loc["x", "y"])
    (0.5, 0.5)
    """
    Bd = pd.DataFrame(B)
    X = Bd.to_numpy(dtype=float)
    n = X.shape[0]
    a = X.T @ X
    s = np.diag(a)
    b = s[:, None] - a
    c = s[None, :] - a
    d = n - a - b - c
    with np.errstate(divide="ignore", invalid="ignore"):
        if method == "jaccard":
            S = a / (a + b + c)
        elif method == "sorgenfrei":
            S = a ** 2 / ((a + b) * (a + c))
        elif method == "ochiai":
            S = a / np.sqrt((a + b) * (a + c))
        elif method == "dice":
            S = 2 * a / (2 * a + b + c)
        elif method == "kulczynski":
            S = 0.5 * (a / (a + b) + a / (a + c))
        elif method == "russell_rao":
            S = a / n
        elif method == "phi":
            S = (a * d - b * c) / np.sqrt((a + b) * (c + d) * (a + c) * (b + d))
        else:
            raise ValueError(f"unknown method {method!r}; use one of {SIMILARITY_MEASURES}")
    S = np.nan_to_num(S)
    np.fill_diagonal(S, 1.0)
    return pd.DataFrame(S, index=Bd.columns, columns=Bd.columns)


def alarm_similarity(log: AlarmLog, *, freq="1min", mode: str = "active", method: str = "jaccard",
                     dilate: int = 0, alarms=None, min_count: int = 1, default_duration=None) -> pd.DataFrame:
    """Similarity of alarms from their binary sequences on a time grid.

    Parameters
    ----------
    freq : time-like
        Bin width of the binary matrix.
    mode : {"active", "activation"}
        Active state (needs end times) or activation instants.
    dilate : int
        Extend every 1 by this many bins on both sides, so that alarms that
        annunciate within the tolerance count as co-occurring (a simple
        treatment of occurrence delays).
    min_count : int
        Ignore alarms with fewer activations.
    """
    a = log.alarms_only()
    if alarms is None:
        vc = a.to_frame()["alarm"].value_counts()
        alarms = sorted(vc[vc >= min_count].index)
    B = a.to_binary(freq, mode=mode, alarms=alarms, default_duration=default_duration)
    if dilate > 0:
        B = B.rolling(2 * dilate + 1, center=True, min_periods=1).max().astype(np.uint8)
    return binary_similarity(B, method)


def lagged_correlation(log: AlarmLog, a: str, b: str, *, freq="10s", max_lag: int = 60) -> pd.Series:
    """Cross-correlation of the activation sequences of ``a`` and ``b`` over lags.

    A positive lag :math:`\\ell` means ``b`` follows ``a`` by :math:`\\ell` bins.
    The location of the maximum estimates the occurrence delay of the pair
    (Hu, Wang & Chen, 2015), its height the strength of the correlation.
    """
    B = log.to_binary(freq, mode="activation", alarms=[a, b])
    x = B[a].to_numpy(float)
    y = B[b].to_numpy(float)
    x = (x - x.mean()) / (x.std() or 1)
    y = (y - y.mean()) / (y.std() or 1)
    n = len(x)
    out = {}
    for lag in range(-max_lag, max_lag + 1):
        if lag >= 0:
            v = np.dot(x[: n - lag], y[lag:]) / max(n - lag, 1)
        else:
            v = np.dot(x[-lag:], y[: n + lag]) / max(n + lag, 1)
        out[lag] = v
    return pd.Series(out, name=f"{a}->{b}")


def correlation_delays(log: AlarmLog, alarms=None, *, freq="10s", max_lag: int = 60, min_count: int = 5) -> pd.DataFrame:
    """Best lag and correlation for every pair of alarms (long table)."""
    a_log = log.alarms_only()
    if alarms is None:
        vc = a_log.to_frame()["alarm"].value_counts()
        alarms = sorted(vc[vc >= min_count].index)
    B = a_log.to_binary(freq, mode="activation", alarms=alarms).to_numpy(float)
    Z = (B - B.mean(0)) / np.where(B.std(0) > 0, B.std(0), 1)
    n = len(Z)
    F = np.fft.rfft(Z, n=2 * n, axis=0)
    rows = []
    for i in range(len(alarms)):
        cc = np.fft.irfft(np.conj(F[:, [i]]) * F, n=2 * n, axis=0)  # cc[l] = sum_t z_i(t) z_j(t+l)
        for j in range(len(alarms)):
            if i == j:
                continue
            pos = cc[: max_lag + 1, j] / n
            neg = cc[-max_lag:, j] / n if max_lag > 0 else np.array([])
            lags = np.r_[np.arange(0, max_lag + 1), np.arange(-max_lag, 0)]
            vals = np.r_[pos, neg]
            k = int(np.argmax(vals))
            rows.append({"a": alarms[i], "b": alarms[j], "lag_bins": int(lags[k]), "correlation": float(vals[k])})
    return pd.DataFrame(rows).sort_values("correlation", ascending=False).reset_index(drop=True)


def ascm_order(S: pd.DataFrame, method: str = "average") -> list:
    """Order of the alarms that brings similar alarms next to each other (for the ASCM plot)."""
    D = np.clip(1 - S.to_numpy(), 0, None)
    np.fill_diagonal(D, 0)
    if len(D) < 3:
        return list(S.index)
    Z = linkage(squareform(D, checks=False), method=method)
    return [S.index[i] for i in leaves_list(Z)]


class AlarmClusterer(ClusterMixin, BaseEstimator):
    """Groups of correlated alarms (hierarchical clustering of the similarity matrix).

    Parameters
    ----------
    method : str
        Similarity measure (:data:`SIMILARITY_MEASURES`).
    threshold : float
        Alarms are grouped while their (average-linkage) similarity exceeds it.
    freq, mode, dilate, min_count : see :func:`alarm_similarity`.

    Attributes
    ----------
    similarity_ : DataFrame
    labels_ : ndarray
        Group of each alarm in ``similarity_.index`` order.
    groups_ : list of list
        Groups with at least two alarms, largest first.
    """

    def __init__(self, method: str = "jaccard", threshold: float = 0.5, freq="1min", mode: str = "active",
                 dilate: int = 1, min_count: int = 3, linkage: str = "average"):
        self.method = method
        self.threshold = threshold
        self.freq = freq
        self.mode = mode
        self.dilate = dilate
        self.min_count = min_count
        self.linkage = linkage

    def fit(self, X: AlarmLog, y=None):
        self.similarity_ = alarm_similarity(X, freq=self.freq, mode=self.mode, method=self.method,
                                            dilate=self.dilate, min_count=self.min_count,
                                            default_duration="1min")
        S = self.similarity_
        if len(S) < 2:
            self.labels_ = np.zeros(len(S), dtype=int)
        else:
            D = np.clip(1 - S.to_numpy(), 0, None)
            np.fill_diagonal(D, 0)
            Z = linkage(squareform(D, checks=False), method=self.linkage)
            self.labels_ = fcluster(Z, 1 - self.threshold, criterion="distance") - 1
        groups = {}
        for a, lab in zip(S.index, self.labels_):
            groups.setdefault(int(lab), []).append(a)
        self.groups_ = sorted([g for g in groups.values() if len(g) > 1], key=len, reverse=True)
        return self


def redundant_pairs(log: AlarmLog, threshold: float = 0.8, **kw) -> pd.DataFrame:
    """Pairs of alarms whose similarity exceeds ``threshold`` (candidates for removal or grouping)."""
    S = alarm_similarity(log, **kw)
    rows = []
    idx = list(S.index)
    for i in range(len(idx)):
        for j in range(i + 1, len(idx)):
            v = S.iat[i, j]
            if v >= threshold:
                rows.append({"a": idx[i], "b": idx[j], "similarity": float(v)})
    return pd.DataFrame(rows, columns=["a", "b", "similarity"]).sort_values("similarity", ascending=False).reset_index(drop=True)


def first_out_alarms(episodes, labels=None) -> pd.DataFrame:
    """How often each alarm is the first of an episode (first-out alarm), overall and per label."""
    seqs = as_sequences(episodes)
    if labels is None and hasattr(episodes, "labels"):
        labels = episodes.labels
    firsts = [s[0] for s in seqs if s]
    tot = Counter(firsts)
    out = pd.DataFrame({"alarm": list(tot), "first_count": list(tot.values())})
    occ = Counter(a for s in seqs for a in set(s))
    out["episodes_with_alarm"] = out["alarm"].map(occ)
    out["first_share"] = out["first_count"] / out["episodes_with_alarm"]
    if labels is not None and any(lab is not None for lab in labels):
        lab_of = {}
        for s, lab in zip(seqs, labels):
            if s:
                lab_of.setdefault(s[0], Counter())[lab] += 1
        out["main_label"] = out["alarm"].map(lambda a: lab_of[a].most_common(1)[0][0])
        out["label_purity"] = out["alarm"].map(lambda a: lab_of[a].most_common(1)[0][1] / sum(lab_of[a].values()))
    return out.sort_values("first_count", ascending=False).reset_index(drop=True)


class AlarmEmbedding(BaseEstimator):
    """Unsupervised embedding of alarms from their contexts ("alarm2vec").

    Alarms are treated as the words of a language and the traces or floods as
    its sentences (Cai et al., 2019): two alarms are similar if they occur in
    the same contexts, even if they never occur together. The co-occurrence
    counts within a window of ``window`` positions are turned into positive
    pointwise mutual information and factorised by a truncated SVD, which is
    the closed-form counterpart of the skip-gram word2vec model and needs no
    training loop.

    Parameters
    ----------
    n_components : int
    window : int
        Context: this many events before and after.
    min_count : int
        Alarms seen fewer times are ignored.

    Attributes
    ----------
    states_ : list
    embedding_ : DataFrame of shape (n_states, n_components)

    Examples
    --------
    >>> seqs = [["a", "x", "b"], ["a", "y", "b"]] * 10 + [["c", "z", "d"]] * 10
    >>> e = AlarmEmbedding(n_components=6, window=1, min_count=1).fit(seqs)
    >>> e.most_similar("x", 1)[0][0]
    'y'
    """

    def __init__(self, n_components: int = 8, window: int = 3, min_count: int = 5):
        self.n_components = n_components
        self.window = window
        self.min_count = min_count

    def fit(self, X, y=None):

        from .log import as_sequences

        seqs = [list(q) for q in as_sequences(X)]
        cnt = Counter(a for q in seqs for a in q)
        self.states_ = sorted((a for a, c in cnt.items() if c >= self.min_count), key=str)
        idx = {a: i for i, a in enumerate(self.states_)}
        n = len(self.states_)
        C = np.zeros((n, n))
        for q in seqs:
            ii = [idx[a] for a in q if a in idx]
            for p, i in enumerate(ii):
                for j in ii[max(0, p - self.window):p] + ii[p + 1:p + 1 + self.window]:
                    C[i, j] += 1
        tot = C.sum()
        if tot == 0:
            raise ValueError("no co-occurrences: lower min_count or widen the window")
        row, col = C.sum(1, keepdims=True), C.sum(0, keepdims=True)
        with np.errstate(divide="ignore", invalid="ignore"):
            pmi = np.log(C * tot / (row * col))
        ppmi = np.where(np.isfinite(pmi) & (pmi > 0), pmi, 0.0)
        U, sv, _ = np.linalg.svd(ppmi, full_matrices=False)
        k = min(self.n_components, n)
        self.embedding_ = pd.DataFrame(U[:, :k] * np.sqrt(sv[:k]), index=self.states_,
                                       columns=[f"e{i + 1}" for i in range(k)])
        return self

    def similarity(self) -> pd.DataFrame:
        """Cosine similarity of the embedding vectors."""
        E = self.embedding_.to_numpy()
        nrm = np.linalg.norm(E, axis=1, keepdims=True)
        E = E / np.where(nrm > 0, nrm, 1.0)
        return pd.DataFrame(E @ E.T, index=self.states_, columns=self.states_)

    def most_similar(self, alarm: str, k: int = 5) -> list[tuple[str, float]]:
        s = self.similarity()[alarm].drop(alarm).sort_values(ascending=False).head(k)
        return [(a, float(v)) for a, v in s.items()]

    def transform(self, X) -> np.ndarray:
        """Mean embedding vector of every sequence (a dense feature vector for any classifier)."""
        from .log import as_sequences

        E = self.embedding_
        out = np.zeros((len(as_sequences(X)), E.shape[1]))
        for i, q in enumerate(as_sequences(X)):
            known = [a for a in q if a in E.index]
            if known:
                out[i] = E.loc[known].to_numpy().mean(0)
        return out
