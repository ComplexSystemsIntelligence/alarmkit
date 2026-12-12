"""From analysis to operation: validation, model cards, monitoring and the online assistant.

The models of alarm management live in a changing plant: limits are moved,
equipment is replaced, operating modes come and go, and the performance of an
alarm system decays (thesis ch. 2). This module closes the loop:

* :class:`EpisodeSplit` validates on later episodes than it trains on;
* :class:`ModelCard`, :func:`save_model`, :func:`load_model` document and
  version the models;
* :class:`KPIDriftMonitor` watches daily KPIs for a change (Page–Hinkley test);
* :class:`OnlineAssistant` applies suppression rules, flood recognition,
  prediction and action recommendation event by event, as a control-room
  application would;
* :func:`benchmark` runs the standard task suite on a dataset.
"""

from __future__ import annotations

import json
import pickle
from collections import deque
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import BaseCrossValidator

from . import __version__
from .log import AlarmLog, to_timedelta

__all__ = ["EpisodeSplit", "ModelCard", "save_model", "load_model", "KPIDriftMonitor", "OnlineAssistant",
           "benchmark", "time_split"]


class EpisodeSplit(BaseCrossValidator):
    """Forward-chaining split of time-ordered episodes.

    Fold :math:`i` trains on the first :math:`i` blocks and tests on block
    :math:`i+1`, so that a model is never tested on episodes older than its
    training data (the information of the future must not leak into the past).
    """

    def __init__(self, n_splits: int = 5, gap: int = 0):
        self.n_splits = n_splits
        self.gap = gap

    def get_n_splits(self, X=None, y=None, groups=None):
        return self.n_splits

    def split(self, X, y=None, groups=None):
        n = len(X)
        edges = np.linspace(0, n, self.n_splits + 2).astype(int)
        for i in range(1, self.n_splits + 1):
            tr = np.arange(0, max(edges[i] - self.gap, 0))
            te = np.arange(edges[i], edges[i + 1])
            if len(tr) and len(te):
                yield tr, te

    def _iter_test_indices(self, X=None, y=None, groups=None):  # pragma: no cover - required by the base class
        for _, te in self.split(X, y, groups):
            yield te


def time_split(log: AlarmLog, fraction: float = 0.5) -> tuple[AlarmLog, AlarmLog]:
    """Split a log at the time that leaves ``fraction`` of the span in the first part."""
    t = log.start_time + fraction * log.span
    return log.filter(end=t), log.filter(start=t)


@dataclass
class ModelCard:
    """Documentation of a deployed alarm-management model."""

    name: str
    task: str
    version: str = "1.0"
    created: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    alarmkit_version: str = __version__
    data: dict = field(default_factory=dict)
    parameters: dict = field(default_factory=dict)
    metrics: dict = field(default_factory=dict)
    intended_use: str = ""
    limitations: str = ""
    approved_by: str = ""

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, default=str)

    def to_markdown(self) -> str:
        lines = [f"# Model card: {self.name}", "", f"*Task:* {self.task}  ", f"*Version:* {self.version}  ",
                 f"*Created:* {self.created} (alarmkit {self.alarmkit_version})", ""]
        for title, d in (("Data", self.data), ("Parameters", self.parameters), ("Metrics", self.metrics)):
            lines += [f"## {title}", ""] + [f"- **{k}**: {v}" for k, v in d.items()] + [""]
        lines += ["## Intended use", "", self.intended_use or "-", "", "## Limitations", "", self.limitations or "-", ""]
        lines += ["## Approval", "", self.approved_by or "not yet approved", ""]
        return "\n".join(lines)


def _params(model) -> dict:
    try:
        return {k: (v if isinstance(v, (int, float, str, bool, type(None))) else repr(v))
                for k, v in model.get_params(deep=False).items()}
    except Exception:  # pragma: no cover
        return {}


def save_model(model, path, card: ModelCard | None = None) -> Path:
    """Save a model (pickle) with its model card (JSON and Markdown) into a directory."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    with open(p / "model.pkl", "wb") as fh:
        pickle.dump(model, fh)
    card = card or ModelCard(name=type(model).__name__, task="")
    if not card.parameters:
        card.parameters = _params(model)
    (p / "model_card.json").write_text(card.to_json(), encoding="utf-8")
    (p / "MODEL_CARD.md").write_text(card.to_markdown(), encoding="utf-8")
    return p


def load_model(path):
    """Load a model saved by :func:`save_model`; returns ``(model, card)``.

    Only load models from trusted locations: unpickling runs code.
    """
    p = Path(path)
    with open(p / "model.pkl", "rb") as fh:
        model = pickle.load(fh)  # noqa: S301 - trusted, self-produced files
    card = ModelCard(**json.loads((p / "model_card.json").read_text(encoding="utf-8")))
    return model, card


class KPIDriftMonitor:
    """Detect a lasting change in alarm KPIs with the Page–Hinkley test.

    Parameters
    ----------
    delta : float
        Tolerated change, in units of the baseline standard deviation.
    threshold : float
        Alarm threshold of the cumulative statistic (same units).
    direction : {"up", "down", "both"}

    Examples
    --------
    >>> import pandas as pd
    >>> s = pd.Series([10, 11, 9, 10, 10, 11, 10, 9, 30, 31, 29, 32])
    >>> KPIDriftMonitor(threshold=5).fit(s[:8]).detect(s)["drift"].tolist()[7:9]
    [False, True]
    """

    def __init__(self, delta: float = 0.5, threshold: float = 5.0, direction: str = "up"):
        self.delta = delta
        self.threshold = threshold
        self.direction = direction

    def fit(self, baseline):
        b = pd.DataFrame(baseline)
        self.mean_ = b.mean()
        self.std_ = b.std(ddof=1).replace(0, 1.0).fillna(1.0)
        return self

    def detect(self, values) -> pd.DataFrame:
        X = pd.DataFrame(values)
        Z = (X - self.mean_) / self.std_
        out = pd.DataFrame(index=X.index)
        flags = np.zeros(len(X), dtype=bool)
        for c in X.columns:
            z = Z[c].to_numpy()
            up = dn = 0.0
            m_up = m_dn = 0.0
            col = np.zeros(len(z), dtype=bool)
            for i, v in enumerate(z):
                up += v - self.delta
                dn += -v - self.delta
                m_up, m_dn = min(m_up, up), min(m_dn, dn)
                hit_up = up - m_up > self.threshold
                hit_dn = dn - m_dn > self.threshold
                if (self.direction in ("up", "both") and hit_up) or (self.direction in ("down", "both") and hit_dn):
                    col[i] = True
                    up = dn = m_up = m_dn = 0.0
            out[f"{c}_drift"] = col
            flags |= col
        out["drift"] = flags
        return out


class OnlineAssistant:
    """Event-by-event operator support.

    For every incoming event the assistant updates the set of active alarms
    and the recent history and returns its annotations: whether a suppression
    rule predicted the alarm, whether a flood is in progress and which
    historical flood it resembles, the expected next alarms, and the actions
    that operators took in similar situations.

    Parameters
    ----------
    rules : SuppressionRules, optional
    predictor : NextAlarmPredictor or ProgressionPredictor, optional
    flood_classifier : FloodClassifier, optional
    recommender : ActionRecommender, optional
    flood_threshold : int
    window : time-like
        Flood window and memory of the recent history.
    """

    def __init__(self, rules=None, predictor=None, flood_classifier=None, recommender=None,
                 flood_threshold: int = 10, window="10min", history: int = 30):
        self.rules = rules
        self.predictor = predictor
        self.flood_classifier = flood_classifier
        self.recommender = recommender
        self.flood_threshold = flood_threshold
        self.window = to_timedelta(window)
        self.history = history
        self.reset()

    def reset(self):
        self.recent = deque()
        self.seq = deque(maxlen=self.history)
        self.flood_events = []
        self.in_flood = False
        self._rule_index = {}
        if self.rules is not None and len(self.rules.rules_):
            for r in self.rules.rules_.itertuples():
                self._rule_index.setdefault(r.consequent, []).append((tuple(r.states[:-1]), r.transition_confidence,
                                                                      r.rule))
        return self

    def _rule_hit(self, alarm: str):
        """Order-only check of the rules: the antecedent states occurred, in order, in the recent history."""
        hist = list(self.seq)
        best = None
        for ante, conf, rid in self._rule_index.get(alarm, []):
            k = 0
            for s in hist:
                if k < len(ante) and s == ante[k]:
                    k += 1
            if k == len(ante) and (best is None or conf > best[0]):
                best = (conf, rid)
        return best

    def process(self, alarm: str, time, kind: str = "alarm") -> dict:
        t = pd.Timestamp(time)
        out = {"time": t, "alarm": alarm, "kind": kind}
        if kind in ("alarm", "warning"):
            hit = self._rule_hit(alarm)
            out["suppressible"] = hit is not None
            out["rule"] = hit[1] if hit else None
            out["rule_confidence"] = hit[0] if hit else None
            self.recent.append(t)
            while self.recent and t - self.recent[0] > self.window:
                self.recent.popleft()
            rate = len(self.recent)
            if not self.in_flood and rate >= self.flood_threshold:
                self.in_flood = True
                self.flood_events = list(self.seq)[-rate + 1:] + [alarm] if rate > 1 else [alarm]
            elif self.in_flood:
                self.flood_events.append(alarm)
                if rate < self.flood_threshold // 2:
                    self.in_flood = False
                    self.flood_events = []
            out["rate_10min"] = rate
            out["in_flood"] = self.in_flood
            self.seq.append(alarm)
            if self.in_flood and self.flood_classifier is not None and len(self.flood_events) >= 3:
                p = self.flood_classifier.predict([self.flood_events])[0]
                out["flood_class"] = p
            if self.predictor is not None:
                try:
                    probs = self.predictor.predict_proba([list(self.seq)])[0]
                    idx = np.argsort(-probs)[:3]
                    out["next"] = [(self.predictor.classes_[i], round(float(probs[i]), 3)) for i in idx]
                except Exception:  # pragma: no cover - unknown symbols etc.
                    out["next"] = []
            if self.recommender is not None:
                rec = self.recommender.recommend(list(self.seq)[-10:], k=1)
                out["recommended_action"] = rec["action"].iloc[0] if len(rec) else None
                out["recommendation_probability"] = float(rec["probability"].iloc[0]) if len(rec) else None
        else:
            self.seq.append(alarm)
        return out

    def run(self, log: AlarmLog) -> pd.DataFrame:
        """Process a whole log (replay) and return one row of annotations per event."""
        self.reset()
        rows = [self.process(a, t, k) for a, t, k in zip(log["alarm"], log["start"], log["kind"])]
        return pd.DataFrame(rows)


def benchmark(data, *, label: str = "fault_id", split: float = 0.5, random_state: int = 0) -> pd.DataFrame:
    """The standard task suite of alarmkit on one dataset.

    ``data`` is an :class:`AlarmLog` or a simulation result. The log is split
    in time (first ``split`` share for training). Tasks: load KPIs, chatter
    reduction, suppression (rules learned on the training part applied to the
    test part), next-alarm prediction (top-1/top-3, Markov and progression
    models), fault isolation from traces (when ``label`` exists) and flood
    classification.

    Returns
    -------
    DataFrame with ``task``, ``method``, ``metric``, ``value``.
    """
    from .diagnosis import AlarmFaultClassifier
    from .floods import FloodClassifier, flood_episodes
    from .kpi import load_metrics
    from .patterns import MultiTemporalMiner, SuppressionRules
    from .prediction import NextAlarmPredictor, ProgressionPredictor, next_event_dataset, top_k_accuracy
    from .preprocessing import ChatterFilter, DurationFilter

    log = data.log if hasattr(data, "log") else data
    rows = []

    def add(task, method, metric, value):
        rows.append({"task": task, "method": method, "metric": metric, "value": value})

    lm = load_metrics(log, by="console" if "console" in log.columns else None)
    for k in ("avg_per_10min", "peak_per_10min", "pct_time_in_flood", "top10_share"):
        add("load", "kpi", k, float(lm[k]))
    n0 = len(log.alarms_only())
    clean = ChatterFilter().fit_transform(log)
    add("nuisance", "ChatterFilter", "reduction", 1 - len(clean.alarms_only()) / max(n0, 1))
    if log.has_ends():
        clean = DurationFilter().fit_transform(clean)
        add("nuisance", "Chatter+DurationFilter", "reduction", 1 - len(clean.alarms_only()) / max(n0, 1))
    train, test = time_split(clean, split)
    rules = SuppressionRules(min_confidence=0.8, min_count=3,
                             miner=MultiTemporalMiner(window="5min", min_support=0.02, min_confidence=0.05,
                                                      max_length=3, max_duration=3600)).fit(train.alarms_only())
    ap = rules.apply(test.alarms_only()).to_frame()
    add("suppression", "SuppressionRules", "n_rules", len(rules.rules_))
    add("suppression", "SuppressionRules", "suppressed_share", float(ap["suppressed"].mean()) if len(ap) else 0.0)
    tr_eps = train.segment("60s", min_events=2)
    te_eps = test.segment("60s", min_events=2)
    Xtr, ytr = next_event_dataset(tr_eps, max_prefix=10, dedupe=True)
    Xte, yte = next_event_dataset(te_eps, max_prefix=10, dedupe=True)
    if len(Xte) > 2000:
        sel = np.random.default_rng(random_state).choice(len(Xte), 2000, replace=False)
        Xte, yte = [Xte[i] for i in sel], [yte[i] for i in sel]
    for name, m in (("Markov", NextAlarmPredictor(max_order=3, dedupe=True)), ("Progression", ProgressionPredictor())):
        m.fit(tr_eps.sequences) if name == "Progression" else m.fit(Xtr, ytr)
        P = m.predict_proba(Xte)
        add("next alarm", name, "top1", top_k_accuracy(m, Xte, yte, 1, proba=P))
        add("next alarm", name, "top3", top_k_accuracy(m, Xte, yte, 3, proba=P))
    if label in log.columns:
        def lab_eps(lg):
            e = lg.alarms_only().segment("60s", min_events=2)
            df = lg.alarms_only().to_frame()
            labs = []
            for ep in e.episodes:
                m = df[(df["start"] >= ep.times[0]) & (df["start"] <= ep.times[-1])][label]
                ab = m[m != 0]
                labs.append(ab.mode().iloc[0] if len(ab) else 0)
            return e.with_labels(labs)

        etr, ete = lab_eps(train), lab_eps(test)
        etr = etr.filter(mask=[lab != 0 for lab in etr.labels])
        ete = ete.filter(mask=[lab != 0 and lab in set(etr.labels) for lab in ete.labels])
        if len(etr) > 5 and len(ete) > 2:
            clf = AlarmFaultClassifier(first_k=5).fit(etr, etr.labels)
            add("fault isolation", "bag+RF (first 5)", "accuracy", float(clf.score(ete, ete.labels)))
        ftr = flood_episodes(train, label=label, unique=True)
        fte = flood_episodes(test, label=label, unique=True)
        keep = set(ftr.labels)
        fte = fte.filter(mask=[lab in keep for lab in fte.labels])
        if len(ftr) > 3 and len(fte) > 1:
            fc = FloodClassifier(n_neighbors=1).fit(ftr, ftr.labels)
            add("flood classification", "Smith-Waterman 1-NN", "accuracy", float(fc.score(fte, fte.labels)))
    return pd.DataFrame(rows)
