"""Fault diagnosis from alarms and what the models reveal about the alarm system.

The alarms that follow a malfunction form its fingerprint. Classifiers of
alarm episodes isolate the fault early; the similarity and complexity of the
fingerprints show which faults are hard to tell apart (thesis ch. 4) and the
embedding layer of a recurrent classifier maps the alarms into a space where
similar alarms lie close and important ones lie far from the origin (thesis
ch. 6) — hints for prioritisation and for missing alarms.
"""

from __future__ import annotations

from collections import Counter

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import pdist, squareform
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.pipeline import make_pipeline

from ._base import AccuracyScoreMixin
from .log import as_sequences
from .preprocessing import BagOfAlarms, FirstAlarmsEncoder, SequenceVectorizer

__all__ = ["AlarmFaultClassifier", "fault_signatures", "fault_similarity", "first_alarm_types",
           "fault_complexity", "EmbeddingAnalysis", "alarm_importance"]


class AlarmFaultClassifier(AccuracyScoreMixin, ClassifierMixin, BaseEstimator):
    """Fault isolation from alarm episodes with any scikit-learn classifier.

    Parameters
    ----------
    representation : {"bag", "ngram", "first"}
        Bag of alarms (presence), n-grams of consecutive alarms, or the first
        ``k`` distinct alarms.
    first_k : int, optional
        Use only the first ``k`` events of each episode (early isolation).
    estimator : classifier, optional
        Default: random forest with 300 trees.

    Examples
    --------
    >>> from alarmkit.datasets import make_alarm_sequences
    >>> es = make_alarm_sequences(n_per_class=30, random_state=0)
    >>> clf = AlarmFaultClassifier().fit(es[:100], es.labels[:100])
    >>> clf.score(es[100:], es.labels[100:]) > 0.8
    True
    """

    def __init__(self, representation: str = "bag", first_k: int | None = None, estimator=None, k: int = 3):
        self.representation = representation
        self.first_k = first_k
        self.estimator = estimator
        self.k = k

    def _vectorizer(self):
        if self.representation == "bag":
            return BagOfAlarms(binary=True, first_k=self.first_k)
        if self.representation == "ngram":
            return SequenceVectorizer(ngram_range=(1, 2), first_k=self.first_k)
        if self.representation == "first":
            return FirstAlarmsEncoder(k=self.k)
        raise ValueError("representation must be 'bag', 'ngram' or 'first'")

    def fit(self, X, y):
        from sklearn.ensemble import RandomForestClassifier

        est = clone(self.estimator) if self.estimator is not None else RandomForestClassifier(300, random_state=0)
        self.pipeline_ = make_pipeline(self._vectorizer(), est)
        y = np.asarray(list(y))
        if y.dtype == object:
            y = y.astype(str)
        self.pipeline_.fit(as_sequences(X), y)
        self.classes_ = self.pipeline_.classes_
        return self

    def predict(self, X):
        return self.pipeline_.predict(as_sequences(X))

    def predict_proba(self, X):
        return self.pipeline_.predict_proba(as_sequences(X))

    def feature_importance(self) -> pd.Series:
        """Importance of the features (alarms or n-grams) for tree-based estimators."""
        vec, est = self.pipeline_.steps[0][1], self.pipeline_.steps[-1][1]
        imp = getattr(est, "feature_importances_", None)
        if imp is None:
            raise AttributeError("the estimator has no feature_importances_")
        return pd.Series(imp, index=vec.get_feature_names_out()).sort_values(ascending=False)


def fault_signatures(episodes, labels=None, min_share: float = 0.3) -> pd.DataFrame:
    """Alarms that appear in at least ``min_share`` of the episodes of each fault."""
    seqs = as_sequences(episodes)
    labels = labels if labels is not None else episodes.labels
    rows = []
    for lab in sorted(set(labels), key=str):
        S = [set(s) for s, l_ in zip(seqs, labels) if l_ == lab]
        cnt = Counter(a for s in S for a in s)
        for a, c in cnt.most_common():
            if c / len(S) >= min_share:
                rows.append({"fault": lab, "alarm": a, "share": c / len(S), "episodes": len(S)})
    return pd.DataFrame(rows, columns=["fault", "alarm", "share", "episodes"])


def fault_similarity(episodes, labels=None, min_share: float = 0.3) -> pd.DataFrame:
    """Jaccard similarity of the alarm sets of the faults (thesis eq. 4.8).

    .. math:: \\mathrm{Sim}_{i,j}=\\frac{|E_i\\cap E_j|}{|E_i\\cup E_j|}

    :math:`E_i` is the set of alarms raised by fault :math:`i` (its
    signature). Pairs with high similarity are hard to isolate from alarms.
    """
    sig = fault_signatures(episodes, labels, min_share)
    sets = {f: set(g["alarm"]) for f, g in sig.groupby("fault")}
    faults = sorted(sets, key=str)
    M = pd.DataFrame(0.0, index=faults, columns=faults)
    for a in faults:
        for b in faults:
            u = sets[a] | sets[b]
            M.at[a, b] = len(sets[a] & sets[b]) / len(u) if u else 0.0
    return M


def first_alarm_types(episodes, labels=None) -> pd.DataFrame:
    """Number of different first alarms after each fault (thesis Table 4.7) and the most common one."""
    seqs = as_sequences(episodes)
    labels = labels if labels is not None else episodes.labels
    rows = []
    for lab in sorted(set(labels), key=str):
        firsts = [s[0] for s, l_ in zip(seqs, labels) if l_ == lab and s]
        c = Counter(firsts)
        rows.append({"fault": lab, "n_first_alarm_types": len(c),
                     "most_common_first": c.most_common(1)[0][0] if c else None,
                     "share_most_common": c.most_common(1)[0][1] / len(firsts) if firsts else np.nan,
                     "episodes": len(firsts)})
    return pd.DataFrame(rows)


def fault_complexity(patterns: pd.DataFrame, fault_states) -> pd.DataFrame:
    """Characterise faults by the frequent sequences that follow them (thesis Table 4.4, Fig. 4.9).

    ``patterns`` are the multi-temporal patterns of a log in which the faults
    are events (see :func:`~alarmkit.patterns.add_fault_events`).
    """
    rows = []
    for f in fault_states:
        p = patterns[(patterns["first"] == f) & (patterns["k"] >= 1)]
        if len(p) == 0:
            rows.append({"fault": f, "n_sequences": 0, "max_length": 0, "max_confidence": np.nan,
                         "support_at_max_conf": np.nan, "first_alarm": None})
            continue
        best = p.loc[p["confidence"].idxmax()]
        rows.append({"fault": f, "n_sequences": len(p), "max_length": int(p["k"].max()),
                     "max_confidence": float(best["confidence"]), "support_at_max_conf": float(best["support"]),
                     "first_alarm": best["states"][1]})
    return pd.DataFrame(rows)


class EmbeddingAnalysis:
    """Analysis of a trained :class:`~alarmkit.prediction.LSTMSequenceClassifier` (thesis ch. 6).

    * PCA of the embedding matrix :math:`\\mathbf{W}`: the position of every
      alarm, and Hotelling's :math:`T^2` as its significance for the
      classification;
    * similarity of alarms :math:`1-d(\\mathbf{w}_i,\\mathbf{w}_j)/d_{\\max}`
      (eq. 6.13) and its dendrogram;
    * PCA of the activities :math:`\\mathbf{H}` of the LSTM units: separability
      of the faults and the number of units actually needed.
    """

    def __init__(self, model):
        self.model = model

    def embedding_pca(self, n_components: int = 2) -> pd.DataFrame:
        E = self.model.embedding_frame()
        Z = E.to_numpy() - E.to_numpy().mean(0)
        U, s, Vt = np.linalg.svd(Z, full_matrices=False)
        k = min(n_components, Vt.shape[0])
        T = Z @ Vt[:k].T
        lam = s[:k] ** 2 / max(len(Z) - 1, 1)
        t2 = np.sum(T ** 2 / np.where(lam > 0, lam, 1), axis=1)
        out = pd.DataFrame(T, index=E.index, columns=[f"PC{i + 1}" for i in range(k)])
        out["T2"] = t2
        out.attrs["explained_variance_ratio"] = (s ** 2 / np.sum(s ** 2))[:k]
        return out.sort_values("T2", ascending=False)

    def similarity(self) -> pd.DataFrame:
        E = self.model.embedding_frame()
        D = squareform(pdist(E.to_numpy()))
        S = 1 - D / (D.max() if D.max() > 0 else 1)
        return pd.DataFrame(S, index=E.index, columns=E.index)

    def linkage(self, method: str = "average"):
        E = self.model.embedding_frame()
        return linkage(E.to_numpy(), method=method, metric="euclidean"), list(E.index)

    def activity_pca(self, X, labels=None, n_components: int = 2):
        """Scores of the episodes on the principal components of their LSTM activities and the eigenvalues."""
        H = self.model.transform(X)
        Z = H - H.mean(0)
        U, s, Vt = np.linalg.svd(Z, full_matrices=False)
        k = min(n_components, Vt.shape[0])
        scores = pd.DataFrame(Z @ Vt[:k].T, columns=[f"PC{i + 1}" for i in range(k)])
        if labels is not None:
            scores["label"] = list(labels)
        eig = s ** 2 / max(len(Z) - 1, 1)
        return scores, eig


def alarm_importance(model, X, y, alarms=None, scoring=None) -> pd.Series:
    """Drop in accuracy when an alarm is removed from all episodes (model-agnostic importance)."""
    seqs = as_sequences(X)
    y = np.asarray(y, dtype=object)
    base = np.mean(model.predict(seqs) == y)
    alarms = alarms if alarms is not None else sorted({a for s in seqs for a in s})
    out = {}
    for a in alarms:
        red = [[t for t in s if t != a] or ["<none>"] for s in seqs]
        out[a] = base - np.mean(model.predict(red) == y)
    return pd.Series(out, name="importance").sort_values(ascending=False)
