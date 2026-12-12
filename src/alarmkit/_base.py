"""Shared helpers of the estimators."""

from __future__ import annotations

import numpy as np


class AccuracyScoreMixin:
    """Accuracy that tolerates mixed label types (ints, strings, "unknown")."""

    def score(self, X, y, sample_weight=None) -> float:
        pred = np.asarray(self.predict(X), dtype=object)
        y = np.asarray(list(y), dtype=object)
        hit = np.array([str(a) == str(b) for a, b in zip(pred, y)], dtype=float)
        if sample_weight is not None:
            return float(np.average(hit, weights=sample_weight))
        return float(hit.mean()) if len(hit) else float("nan")
