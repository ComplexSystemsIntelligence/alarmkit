"""Multi-temporal patterns of alarms, hierarchical mining, suppression rules and compression.

A multi-temporal pattern connects alarm states by temporal predicates
(Dörgő & Abonyi, IEEE Access 2018; Károly & Abonyi, SMC 2016)::

    s0 =R1=> s1 =R2=> s2 ...,   R in {E, B, D, O}

For an ordered pair of events :math:`e_1, e_2` (:math:`t^s_1\\le t^s_2`):

* **E** (equal): they start and end together (within ``tolerance``);
* **D** (during): :math:`e_2` lies within :math:`e_1` (:math:`t^e_2\\le t^e_1`);
* **O** (overlap): :math:`t^s_2 < t^e_1 < t^e_2`;
* **B** (before): :math:`0\\le t^s_2-t^e_1\\le w`.

The *support* of a pattern is the number of distinct activations of its first
state that start a matching chain of events, normalised by the count of the
most frequent state; the *transition confidence* :math:`P(s_k\\mid\\Phi_{k-1})`
is the ratio of the supports of the pattern and its prefix, the
*confidence* of the sequence their product along the chain (thesis eqs.
4.1–4.7). Patterns whose last transition is highly confident turn into alarm
suppression rules: an alarm that is predicted with high confidence by the
alarms before it carries little new information for the operator.
"""

from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator

from .log import AlarmLog, as_episodes, as_sequences, to_timedelta

__all__ = ["RELATIONS", "relation", "MultiTemporalMiner", "HierarchicalTemporalMiner", "SuppressionRules",
           "add_fault_events", "compress", "run_length_compress", "characteristic_patterns", "pattern_string", "partition_log",
           "transition_times"]

RELATIONS = ("E", "B", "D", "O")


def relation(st1, et1, st2, et2, window: float, tolerance: float = 0.0):
    """Temporal predicate of two events with ``st1 <= st2`` (times in seconds), or ``None``.

    >>> relation(0, 4, 0, 4, 10), relation(1, 4, 2, 6, 10), relation(0, 10, 2, 6, 10), relation(0, 4, 6, 8, 10)
    ('E', 'O', 'D', 'B')
    >>> relation(0, 4, 30, 40, 10) is None
    True
    """
    if abs(st2 - st1) <= tolerance and abs(et2 - et1) <= tolerance:
        return "E"
    if st2 < et1:
        return "D" if et2 <= et1 else "O"
    if 0 <= st2 - et1 <= window:
        return "B"
    return None


def pattern_string(states, relations) -> str:
    """``("a", "b", "c"), ("B", "O")`` → ``"a -B-> b -O-> c"``."""
    out = str(states[0])
    for r, s in zip(relations, states[1:]):
        out += f" -{r}-> {s}"
    return out


class _Events:
    """Sorted events with successor lookup (shared by the miners and the rules)."""

    def __init__(self, data, window: float, tolerance: float, max_duration: float | None):
        rows = []
        if isinstance(data, AlarmLog):
            df = data.to_frame()
            df = df[df["kind"].isin(["alarm", "warning", "event", "action"])]
            t0 = df["start"].min()
            st = (df["start"] - t0).dt.total_seconds().to_numpy()
            et = (df["end"] - t0).dt.total_seconds().to_numpy()
            tr = df["trace"].to_numpy() if "trace" in df else np.zeros(len(df), dtype=int)
            for s, a, b, t in zip(df["alarm"], st, et, tr):
                rows.append((a, b, s, t))
        else:
            for k, e in enumerate(as_episodes(data)):
                off = e.offsets()
                if e.ends is not None:
                    en = np.asarray((e.ends - e.times[0]).total_seconds(), dtype=float)
                else:
                    en = np.full(len(off), np.nan)
                base = k * 1e9
                for s, a, b in zip(e.states, off, en):
                    rows.append((base + a, base + b if not np.isnan(b) else np.nan, s, k))
        rows.sort(key=lambda r: (r[0], str(r[2])))
        self.st = np.array([r[0] for r in rows], dtype=float)
        et = np.array([r[1] for r in rows], dtype=float)
        et = np.where(np.isnan(et), self.st, et)
        if max_duration is not None:
            et = np.minimum(et, self.st + max_duration)
        self.et = et
        self.state = [r[2] for r in rows]
        self.trace = np.array([r[3] for r in rows])
        self.window = window
        self.tolerance = tolerance
        self.n = len(rows)
        self.by_state = defaultdict(list)
        for i, s in enumerate(self.state):
            self.by_state[s].append(i)
        self._succ: dict[int, list] = {}

    def successors(self, i: int) -> list[tuple[int, str]]:
        """(j, relation) for the events that can follow event ``i`` in a pattern."""
        if i in self._succ:
            return self._succ[i]
        hi = int(np.searchsorted(self.st, self.et[i] + self.window, side="right"))
        out = []
        for j in range(i + 1, hi):
            if self.trace[j] != self.trace[i]:
                continue
            r = relation(self.st[i], self.et[i], self.st[j], self.et[j], self.window, self.tolerance)
            if r is not None:
                out.append((j, r))
        self._succ[i] = out
        return out


class MultiTemporalMiner(BaseEstimator):
    """Frequent multi-temporal patterns of alarm (and action/fault) events.

    Parameters
    ----------
    window : time-like
        Maximum gap of the *before* predicate (thesis: 20 min for the VAc
        simulator, 2 min for the SWaT tank).
    min_support : float
        Minimum normalised support (thesis: 0.1).
    min_confidence : float
        Minimum confidence of the sequence (thesis: 0.2).
    min_count : int
        Minimum absolute support (number of supporting first activations).
    max_length : int
        Maximum number of transitions :math:`k`.
    relations : tuple of str
        Predicates to use (default all four).
    tolerance : float
        Seconds within which two starts/ends count as equal.
    max_duration : float, optional
        Clip the end of long-standing events (s) so that they do not "contain"
        everything that follows.
    start_states : list, optional
        Mine only patterns that start with these states (e.g. the faults or
        ``"NORMAL"``).
    states : list, optional
        Restrict the alphabet.

    Attributes
    ----------
    patterns_ : DataFrame
        ``pattern``, ``states``, ``relations``, ``k``, ``count``, ``support``,
        ``transition_confidence``, ``confidence``, ``improvement``.
    state_counts_ : Counter

    Examples
    --------
    >>> import pandas as pd
    >>> df = pd.DataFrame({"alarm": ["a", "b", "a", "b", "c"], "start": [0, 5, 100, 104, 300],
    ...                    "end": [3, 9, 103, 110, 305]})
    >>> m = MultiTemporalMiner(window=10, min_support=0.5, min_confidence=0.5).fit(AlarmLog(df))
    >>> m.patterns_.query("k == 1")[["pattern", "count", "confidence"]].values.tolist()
    [['a -B-> b', 2, 1.0]]
    """

    def __init__(self, window="10min", min_support: float = 0.1, min_confidence: float = 0.2, min_count: int = 2,
                 max_length: int = 5, relations=RELATIONS, tolerance: float = 0.0, max_duration: float | None = None,
                 start_states=None, states=None):
        self.window = window
        self.min_support = min_support
        self.min_confidence = min_confidence
        self.min_count = min_count
        self.max_length = max_length
        self.relations = relations
        self.tolerance = tolerance
        self.max_duration = max_duration
        self.start_states = start_states
        self.states = states

    def _index(self, X):
        return _Events(X, to_timedelta(self.window).total_seconds(), self.tolerance, self.max_duration)

    def fit(self, X, y=None, constraint=None):
        """Mine the patterns of an :class:`AlarmLog` (``trace`` column respected) or an :class:`EpisodeSet`.

        ``constraint(states, relations) -> bool`` can veto candidate patterns
        (used by the hierarchical miner).
        """
        ev = self._index(X)
        self._ev = ev
        allowed = set(self.states) if self.states is not None else None
        counts = Counter(s for s in ev.state if allowed is None or s in allowed)
        self.state_counts_ = counts
        E = max(counts.values()) if counts else 1
        self.norm_ = E
        thr = max(self.min_count, int(np.ceil(self.min_support * E)))
        F0 = {s for s, c in counts.items() if c >= thr}
        starts = F0 if self.start_states is None else {s for s in F0 if s in set(self.start_states)}
        rels = set(self.relations)
        rows = []
        # level 0
        frontier = {}
        for s in sorted(starts, key=str):
            inst = {(i, i) for i in ev.by_state[s]}
            frontier[((s,), ())] = inst
            rows.append(self._row((s,), (), counts[s], counts[s], 1.0, 1.0, E, counts))
        supp = {((s,), ()): counts[s] for s in starts}
        conf = {((s,), ()): 1.0 for s in starts}
        k = 0
        while frontier and k < self.max_length:
            k += 1
            new: dict = defaultdict(set)
            for (states, rs), inst in frontier.items():
                for a, last in inst:
                    for j, r in ev.successors(last):
                        s = ev.state[j]
                        if r not in rels or s not in F0:
                            continue
                        new[(states + (s,), rs + (r,))].add((a, j))
            frontier = {}
            for key, inst in new.items():
                states, rs = key
                if constraint is not None and not constraint(states, rs):
                    continue
                c = len({a for a, _ in inst})
                if c < thr:
                    continue
                parent = (states[:-1], rs[:-1])
                tc = c / supp[parent]
                cf = (c / counts[states[-1]]) if rs[-1] == "D" else tc * conf[parent]
                if cf < self.min_confidence:
                    continue
                supp[key] = c
                conf[key] = cf
                frontier[key] = inst
                rows.append(self._row(states, rs, c, supp[parent], tc, cf, E, counts))
        cols = ["pattern", "states", "relations", "k", "count", "support", "transition_confidence", "confidence",
                "improvement", "first", "last"]
        self.patterns_ = pd.DataFrame(rows, columns=cols).sort_values(["k", "count"], ascending=[True, False]) \
            .reset_index(drop=True)
        self._instances = None
        return self

    @staticmethod
    def _row(states, rs, c, cp, tc, cf, E, counts):
        imp = tc / (counts[states[-1]] / E) if len(states) > 1 else 1.0
        return {"pattern": pattern_string(states, rs), "states": states, "relations": rs, "k": len(rs), "count": c,
                "support": c / E, "transition_confidence": tc, "confidence": cf, "improvement": imp,
                "first": states[0], "last": states[-1]}

    def instances(self, states, relations) -> list[tuple[int, int]]:
        """(first event, last event) index pairs of the chains that match a pattern (in the fitted data)."""
        return _match(self._ev, tuple(states), tuple(relations), set(self.relations))

    def instance_times(self, states, relations) -> pd.DataFrame:
        """Start, end and span (s) of the matching chains — the time distribution of a pattern."""
        ev = self._ev
        rows = []
        for a, b in self.instances(states, relations):
            rows.append({"start": ev.st[a], "end": ev.et[b], "span": ev.st[b] - ev.st[a]})
        return pd.DataFrame(rows)

    def starting_with(self, states) -> pd.DataFrame:
        """Patterns whose first state is one of ``states`` (e.g. the fault events)."""
        st = set(states) if not isinstance(states, str) else {states}
        return self.patterns_[self.patterns_["first"].isin(st)].reset_index(drop=True)

    def pair_support(self) -> pd.DataFrame:
        """Support of the 1-length patterns summed over the predicates (heat map of Fig. 4.8)."""
        p = self.patterns_[self.patterns_["k"] == 1]
        if len(p) == 0:
            return pd.DataFrame()
        t = p.assign(a=p["states"].str[0], b=p["states"].str[1]).groupby(["a", "b"])["support"].sum()
        return t.unstack(fill_value=0.0)


def _match(ev: _Events, states, rels, allowed) -> list[tuple[int, int]]:
    inst = {(i, i) for i in ev.by_state.get(states[0], [])}
    for s, r in zip(states[1:], rels):
        nxt = set()
        for a, last in inst:
            for j, rr in ev.successors(last):
                if rr == r and ev.state[j] == s:
                    nxt.add((a, j))
        inst = nxt
        if not inst:
            break
    return sorted(inst)


def add_fault_events(log: AlarmLog, faults: pd.DataFrame, name: str = "fault", prefix: str = "F") -> AlarmLog:
    """Insert the known faults as events (``kind="event"``) so that patterns can start with them.

    ``faults`` needs ``start``, ``end`` and an id column ``name + "_id"`` (as
    the fault table of :class:`~alarmkit.datasets.PlantSimulator`) or ``name``.
    """
    idc = f"{name}_id" if f"{name}_id" in faults else name
    rows = pd.DataFrame({"alarm": [f"{prefix}{v}" for v in faults[idc]], "tag": [f"{prefix}{v}" for v in faults[idc]],
                         "start": faults["start"].to_numpy(), "end": faults["end"].to_numpy(), "kind": "event",
                         "condition": "FAULT"})
    return log.concat(AlarmLog(rows))


class HierarchicalTemporalMiner(BaseEstimator):
    """Multi-temporal mining over the levels of the plant hierarchy (thesis, ch. 5).

    Mining starts at the top level (e.g. production units). On every lower
    level a candidate pattern is kept only if its image one level up (each
    state replaced by its parent, same predicates) is frequent there. This
    prevents spurious patterns between distant units of a large plant and
    shows how a malfunction spills over from unit to unit, and through which
    units and sensors.

    Parameters
    ----------
    hierarchy : PlantHierarchy
    levels : list of str
        From the top down; ``"tag"`` and ``"alarm"`` are allowed as the lowest levels.
    window, min_support, min_confidence, min_count, max_length, max_duration
        As in :class:`MultiTemporalMiner` (applied on every level).

    Attributes
    ----------
    patterns_ : dict
        Level → patterns DataFrame.
    """

    def __init__(self, hierarchy, levels=("punit", "alarm"), window="60s", min_support: float = 0.01,
                 min_confidence: float = 0.01, min_count: int = 5, max_length: int = 4,
                 max_duration: float | None = None, relations=RELATIONS):
        self.hierarchy = hierarchy
        self.levels = levels
        self.window = window
        self.min_support = min_support
        self.min_confidence = min_confidence
        self.min_count = min_count
        self.max_length = max_length
        self.max_duration = max_duration
        self.relations = relations

    def fit(self, X: AlarmLog, y=None):
        self.patterns_ = {}
        self.miners_ = {}
        prev_level, prev_set = None, None
        base = X.alarms_only() if isinstance(X, AlarmLog) else X
        for lev in self.levels:
            data = base if lev in ("alarm", "state") else self.hierarchy.roll_up(base, lev)
            constraint = None
            if prev_set is not None:
                pl = prev_level
                fs = prev_set

                def constraint(states, rs, pl=pl, fs=fs, lev=lev):
                    up = tuple(self.hierarchy.up(s, lev, pl) for s in states)
                    return (up, rs) in fs

            m = MultiTemporalMiner(window=self.window, min_support=self.min_support,
                                   min_confidence=self.min_confidence, min_count=self.min_count,
                                   max_length=self.max_length, max_duration=self.max_duration,
                                   relations=self.relations)
            m.fit(data, constraint=constraint)
            self.miners_[lev] = m
            self.patterns_[lev] = m.patterns_
            prev_level = lev
            prev_set = set(zip(m.patterns_["states"], m.patterns_["relations"]))
        return self

    def crossings(self, level: str, parent_level: str) -> pd.DataFrame:
        """1-length patterns of ``level`` whose two states belong to different parents (Tables 5.2–5.3)."""
        p = self.patterns_[level]
        p = p[p["k"] == 1].copy()
        if len(p) == 0:
            return p
        pa = p["states"].map(lambda s: self.hierarchy.up(s[0], level, parent_level))
        pb = p["states"].map(lambda s: self.hierarchy.up(s[1], level, parent_level))
        p["from_parent"], p["to_parent"] = pa, pb
        return p[pa != pb].sort_values("transition_confidence", ascending=False).reset_index(drop=True)


class SuppressionRules(BaseEstimator):
    """Alarm suppression rules from multi-temporal patterns (thesis, ch. 4.3.6).

    A pattern :math:`\\Phi_{k-1}\\overset{R_k}{\\Rightarrow}s_k` whose transition
    confidence exceeds ``min_confidence`` predicts :math:`s_k`; an annunciation
    of :math:`s_k` that completes such a chain is *suppressible*. Only
    correctly predicted annunciations are suppressed, so an unexpected alarm
    is always shown; the rules must still be reviewed by a safety expert
    (``review`` column).

    Parameters
    ----------
    min_confidence : float
        Transition-confidence threshold (thesis: 0.8).
    min_count : int
        Minimum support of a rule.
    min_length : int
        Minimum number of transitions of the pattern (1 = pairs).
    exclude : list, optional
        States that must never be suppressed (e.g. priority-1 alarms).
    exclude_repeats : bool
        Drop rules whose consequent already occurs in the antecedent: the
        repetitions of an alarm are the business of chattering filters and
        delay-timers, not of suppression rules.
    miner : MultiTemporalMiner, optional
        Miner used by :meth:`fit` (default settings otherwise).

    Attributes
    ----------
    rules_ : DataFrame
        ``rule``, ``antecedent``, ``relation``, ``consequent``,
        ``transition_confidence``, ``count``, ``k``, ``review``.
    """

    def __init__(self, min_confidence: float = 0.8, min_count: int = 3, min_length: int = 1, exclude=None,
                 exclude_repeats: bool = True, miner: MultiTemporalMiner | None = None):
        self.min_confidence = min_confidence
        self.min_count = min_count
        self.min_length = min_length
        self.exclude = exclude
        self.exclude_repeats = exclude_repeats
        self.miner = miner

    def fit(self, X, y=None):
        from sklearn.base import clone

        m = clone(self.miner) if self.miner is not None else MultiTemporalMiner(min_confidence=0.0)
        m.fit(X)
        return self.from_patterns(m.patterns_, m)

    def from_patterns(self, patterns: pd.DataFrame, miner: MultiTemporalMiner | None = None):
        p = patterns[(patterns["k"] >= self.min_length) & (patterns["transition_confidence"] >= self.min_confidence)
                     & (patterns["count"] >= self.min_count)]
        if self.exclude is not None:
            p = p[~p["last"].isin(set(self.exclude))]
        if self.exclude_repeats:
            p = p[[st[-1] not in st[:-1] for st in p["states"]]]
        rows = []
        for i, r in enumerate(p.itertuples()):
            rows.append({"rule": i, "antecedent": pattern_string(r.states[:-1], r.relations[:-1]),
                         "relation": r.relations[-1], "consequent": r.states[-1], "states": r.states,
                         "relations": r.relations, "transition_confidence": r.transition_confidence,
                         "count": r.count, "k": r.k, "review": "pending"})
        self.rules_ = pd.DataFrame(rows, columns=["rule", "antecedent", "relation", "consequent", "states",
                                                  "relations", "transition_confidence", "count", "k", "review"])
        self.miner_ = miner
        self.window_ = miner.window if miner is not None else "10min"
        self.relations_ = miner.relations if miner is not None else RELATIONS
        return self

    def apply(self, log: AlarmLog, approved_only: bool = False) -> AlarmLog:
        """Mark the annunciations that the rules predict (column ``suppressed`` and ``rule``)."""
        df = log.to_frame().reset_index(drop=True)
        ev = _Events(log, to_timedelta(self.window_).total_seconds(), 0.0,
                     self.miner_.max_duration if self.miner_ is not None else None)
        # map event order of _Events back to rows of df (same sort: start, state)
        order = sorted(range(len(df)), key=lambda i: (df["start"].iat[i], str(df["alarm"].iat[i])))
        keep_kinds = df["kind"].isin(["alarm", "warning", "event", "action"]).to_numpy()
        order = [i for i in order if keep_kinds[i]]
        sup = np.zeros(len(df), dtype=bool)
        rule = np.full(len(df), -1)
        rules = self.rules_ if not approved_only else self.rules_[self.rules_["review"] == "approved"]
        for r in rules.itertuples():
            for _, last in _match(ev, tuple(r.states), tuple(r.relations), set(self.relations_)):
                row = order[last]
                if not sup[row]:
                    sup[row] = True
                    rule[row] = r.rule
        out = df.assign(suppressed=sup, rule=rule)
        return AlarmLog(out)

    def report(self, log: AlarmLog) -> pd.DataFrame:
        """Suppressed and shown annunciations per consequent alarm (Fig. 4.12 of the thesis)."""
        d = self.apply(log).to_frame()
        d = d[d["alarm"].isin(self.rules_["consequent"].unique())]
        g = d.groupby("alarm")["suppressed"]
        out = pd.DataFrame({"total": g.size(), "suppressed": g.sum()})
        out["ratio"] = out["suppressed"] / out["total"]
        out["n_rules"] = self.rules_.groupby("consequent").size()
        return out.sort_values("ratio", ascending=False)

    def approve(self, rules, status: str = "approved"):
        """Record the expert review of rules (ids)."""
        self.rules_.loc[self.rules_["rule"].isin(list(rules)), "review"] = status
        return self


# ----------------------------------------------------------------------------- compression
def run_length_compress(seq) -> list:
    """Remove immediate repetitions: ``a a b b b a`` → ``a b a``.

    >>> run_length_compress(list("aabbba"))
    ['a', 'b', 'a']
    """
    out = []
    for s in seq:
        if not out or out[-1] != s:
            out.append(s)
    return out


def compress(sequences, min_count: int = 2, max_rules: int = 500, dedupe: bool = True):
    """Grammar-based (Re-Pair) compression of alarm sequences.

    The most frequent adjacent pair of symbols in the whole collection is
    repeatedly replaced by a new symbol until no pair occurs ``min_count``
    times. The rules of the grammar are the characteristic sub-sequences of the
    collection; the compressed sequences are short descriptions of each
    episode as a chain of such blocks. This parameter-free compression is the
    first step of the progression prediction of Bántay et al. (I&ECR 2023).

    Returns
    -------
    compressed : list of list
        Sequences over original symbols and rule symbols (``"R0"``, ``"R1"``, ...).
    grammar : dict
        Rule symbol → expansion (tuple of original symbols).
    """
    seqs = [run_length_compress(s) if dedupe else list(s) for s in as_sequences(sequences)]
    grammar: dict[str, tuple] = {}
    for r in range(max_rules):
        pc = Counter()
        for s in seqs:
            for i in range(len(s) - 1):
                pc[(s[i], s[i + 1])] += 1
        if not pc:
            break
        (a, b), c = pc.most_common(1)[0]
        if c < min_count:
            break
        sym = f"R{r}"
        grammar[sym] = grammar.get(a, (a,)) + grammar.get(b, (b,))
        new = []
        for s in seqs:
            out, i = [], 0
            while i < len(s):
                if i < len(s) - 1 and s[i] == a and s[i + 1] == b:
                    out.append(sym)
                    i += 2
                else:
                    out.append(s[i])
                    i += 1
            new.append(out)
        seqs = new
    return seqs, grammar


def characteristic_patterns(sequences, min_count: int = 2) -> pd.DataFrame:
    """Characteristic sub-sequences found by :func:`compress`, with their frequency.

    Returns a frame with ``symbol``, ``pattern`` (tuple), ``length``,
    ``episodes`` (number of sequences that contain it) and ``coverage``
    (fraction of all symbols explained by the pattern).
    """
    seqs = [run_length_compress(s) for s in as_sequences(sequences)]
    comp, gram = compress(seqs, min_count=min_count)
    total = sum(len(s) for s in seqs) or 1
    rows = []
    for sym, exp in gram.items():
        n_ep = sum(1 for s in comp if sym in s)
        occ = sum(s.count(sym) for s in comp)
        rows.append({"symbol": sym, "pattern": exp, "length": len(exp), "episodes": n_ep,
                     "coverage": occ * len(exp) / total})
    return pd.DataFrame(rows, columns=["symbol", "pattern", "length", "episodes", "coverage"]) \
        .sort_values(["coverage", "length"], ascending=False).reset_index(drop=True)



def _contains(seq, pat) -> bool:
    """True if ``pat`` occurs in ``seq`` as a contiguous subsequence."""
    n, k = len(seq), len(pat)
    first = pat[0]
    return any(seq[i] == first and seq[i:i + k] == pat for i in range(n - k + 1))


def partition_log(sequences, patterns=None, min_count: int = 20, top: int | None = None, mode: str = "sequence",
                  min_event_share: float = 0.0):
    """Partition a log into sub-logs by its frequent patterns (Bántay & Abonyi, 2023).

    A process model of a whole alarm and event log is a "spaghetti": too many
    variants are mixed in it. The traces that contain the same frequent
    pattern, however, describe the same operating scenario, and the sub-log
    they form gives a small, readable process model. Every pattern defines
    one sub-log; a trace may belong to several of them.

    Parameters
    ----------
    sequences : EpisodeSet or list of sequences
    patterns : list of sequences or DataFrame, optional
        The patterns that define the sub-logs; by default the characteristic
        patterns of :func:`characteristic_patterns` with ``min_count``.
    top : int, optional
        Keep only the ``top`` patterns of the largest sub-logs.
    mode : {"sequence", "itemset"}
        ``"sequence"``: a trace belongs to the sub-log if it contains the
        pattern as a contiguous sequence; ``"itemset"``: if it contains all
        events of the pattern, in any order (the key events of the paper).
    min_event_share : float
        Events that occur in a smaller share of the traces of a sub-log are
        removed from it (the infrequent-event filter of the paper), which is
        what makes the process model of the sub-log simple.

    Returns
    -------
    (pandas.DataFrame, dict)
        The table of the sub-logs (``pattern``, ``length``, ``traces``,
        ``share`` of the traces, ``events``, ``distinct_events``,
        ``variants``) and a dictionary from the pattern string to the sub-log
        (the list of its, possibly filtered, traces).

    >>> table, parts = partition_log([["a", "b", "c"], ["a", "b"], ["x", "y"], ["x", "y", "a", "b"]], min_count=2)
    >>> table[["pattern", "traces"]].values.tolist()
    [['a > b', 3], ['x > y', 2]]
    """
    seqs = [run_length_compress(s) for s in as_sequences(sequences)]
    if patterns is None:
        patterns = characteristic_patterns(seqs, min_count=min_count)
    if isinstance(patterns, pd.DataFrame):
        pats = [p.split(" > ") if isinstance(p, str) else list(p) for p in patterns["pattern"]]
    else:
        pats = [list(p) for p in patterns]
    rows, parts = [], {}
    for pat in pats:
        if mode == "itemset":
            need = set(pat)
            idx = [i for i, s in enumerate(seqs) if need <= set(s)]
        else:
            idx = [i for i, s in enumerate(seqs) if _contains(s, pat)]
        if not idx:
            continue
        sub = [seqs[i] for i in idx]
        if min_event_share > 0:
            df = Counter(a for q in sub for a in set(q))
            keep = {a for a, c in df.items() if c / len(sub) >= min_event_share} | set(pat)
            sub = [run_length_compress([a for a in q if a in keep]) for q in sub]
        name = " > ".join(map(str, pat))
        parts[name] = sub
        rows.append({"pattern": name, "length": len(pat), "traces": len(idx), "share": len(idx) / len(seqs),
                     "events": sum(map(len, sub)), "distinct_events": len({a for s in sub for a in s}),
                     "variants": len({tuple(s) for s in sub})})
    table = pd.DataFrame(rows, columns=["pattern", "length", "traces", "share", "events", "distinct_events", "variants"])
    table = table.sort_values(["traces", "length"], ascending=False).reset_index(drop=True)
    if top is not None:
        table = table.head(top)
        parts = {k: parts[k] for k in table["pattern"]}
    return table, parts


def transition_times(log: AlarmLog, source: str, target: str, window="30min") -> pd.Series:
    """Delays between the activations of ``source`` and the next activation of ``target``.

    The distribution of these delays shows how fast a malfunction spreads from
    one alarm to the other (thesis ch. 4.3.5); it is typically right-skewed,
    close to lognormal, and its upper quantiles are natural time-outs of a
    suppression rule ``source → target``. ``attrs`` holds the parameters
    ``mu`` and ``sigma`` of the lognormal fit and the share ``followed`` of the
    source activations that were followed by the target within the window.
    """
    df = log.to_frame()
    a = np.sort(df.loc[df["alarm"] == source, "start"].to_numpy())
    b = np.sort(df.loc[df["alarm"] == target, "start"].to_numpy())
    w = to_timedelta(window).to_timedelta64()
    j = np.searchsorted(b, a, side="right")
    ok = j < len(b)
    d = np.full(len(a), np.timedelta64("NaT"), dtype="timedelta64[ns]")
    d[ok] = b[j[ok]] - a[ok]
    keep = ok & (d <= w)
    sec = pd.Series(d[keep] / np.timedelta64(1, "s"), name=f"{source} -> {target} (s)", dtype=float)
    pos = sec[sec > 0]
    sec.attrs = {"followed": float(keep.mean()) if len(a) else 0.0,
                 "mu": float(np.log(pos).mean()) if len(pos) else np.nan,
                 "sigma": float(np.log(pos).std()) if len(pos) > 1 else np.nan}
    return sec
