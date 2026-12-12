"""Bundled data, cached simulations and readers of public alarm benchmarks."""

from __future__ import annotations

from functools import lru_cache
from importlib import resources

import numpy as np
import pandas as pd

from ..log import AlarmLog, EpisodeSet
from .simulator import PlantSimulator, SimulationResult

__all__ = ["load_alkylation", "load_plant", "make_alarm_sequences", "load_tep_alarms", "load_vam_floods",
           "load_swat", "load_vam_sequences"]


def load_alkylation(as_frame: bool = False):
    """Alarm and operator-action log of an industrial HF alkylation plant.

    The anonymised log published with Bántay & Abonyi (PLOS ONE, 2024) and
    analysed in Dörgő's thesis (ch. 2): 28,536 events in 3,956 traces
    (September–December 2020). Event codes 100–499 are alarms (states
    ``A<code>``), codes above 1000 operator actions (``O<code>``); ``tag`` is
    the plant section of the event. The log has activation times only.

    Returns
    -------
    AlarmLog or pandas.DataFrame
        Columns ``alarm``, ``tag``, ``start``, ``kind`` (``"alarm"`` or
        ``"action"``), ``trace``.

    Examples
    --------
    >>> log = load_alkylation()
    >>> len(log), log.filter(kind="action").__len__() > 0
    (28536, True)
    """
    path = resources.files("alarmkit.datasets") / "data" / "alkylation.csv.gz"
    with resources.as_file(path) as p:
        df = pd.read_csv(p, parse_dates=["timestamp"])
    df = df.rename(columns={"timestamp": "start"})
    df["kind"] = np.where(df["kind"].str.lower().str.startswith("alarm"), "alarm", "action")
    df["alarm"] = np.where(df["kind"] == "alarm", "A", "O") + df["event"].astype(str)
    df = df[["alarm", "tag", "start", "kind", "trace", "event"]]
    if as_frame:
        return df
    return AlarmLog(df)


@lru_cache(maxsize=8)
def _cached_plant(days, seed, fault_interval, nuisance, state_based):
    return PlantSimulator(days=days, random_state=seed, fault_interval=fault_interval, nuisance=nuisance,
                          state_based=state_based).run()


def load_plant(days: float = 14, random_state: int = 0, fault_interval: float = 3.0, nuisance: bool = True,
               state_based: bool = False) -> SimulationResult:
    """Simulate (and cache) the benchmark plant of :class:`PlantSimulator`.

    The default is two weeks of operation sampled every 5 s, with a fault
    every three hours on average. Repeated calls with the same arguments
    return the same (cached) result.
    """
    return _cached_plant(float(days), int(random_state), float(fault_interval), bool(nuisance), bool(state_based))


def make_alarm_sequences(n_per_class: int = 50, n_classes: int = 5, n_alarms: int = 30, length: int = 12,
                         noise: float = 0.15, overlap: float = 0.3, random_state: int | None = 0) -> EpisodeSet:
    """Labelled alarm sequences from fault templates (quick tests and didactic examples).

    Each class has a characteristic alarm chain; every sequence follows its
    template with random insertions of unrelated alarms (``noise``),
    occasional swaps of neighbouring alarms and dropped alarms. Templates of
    different classes share a fraction ``overlap`` of their alarms, so that the
    classes are not trivially separable.

    Returns
    -------
    EpisodeSet
        Labels ``"F1"``, ``"F2"``, ...; times one second apart with jitter.
    """
    rng = np.random.default_rng(random_state)
    alarms = [f"X{i:02d}.{'HI' if i % 2 else 'LO'}" for i in range(n_alarms)]
    shared = rng.choice(alarms, size=max(1, int(overlap * length)), replace=False).tolist()
    templates = []
    for _ in range(n_classes):
        own = rng.choice([a for a in alarms if a not in shared], size=length - len(shared), replace=False).tolist()
        t = own + shared
        rng.shuffle(t)
        templates.append(t)
    eps_states, labels = [], []
    for c, tpl in enumerate(templates):
        for _ in range(n_per_class):
            seq = []
            for a in tpl:
                if rng.random() < 0.1:
                    continue  # dropped alarm
                seq.append(a)
                if rng.random() < noise:
                    seq.append(str(rng.choice(alarms)))
            for i in range(len(seq) - 1):
                if rng.random() < 0.1:
                    seq[i], seq[i + 1] = seq[i + 1], seq[i]
            k = max(3, int(len(seq) * rng.uniform(0.7, 1.0)))
            seq = seq[:k]
            eps_states.append(seq)
            labels.append(f"F{c + 1}")
    order = rng.permutation(len(eps_states))
    es = EpisodeSet.from_sequences([eps_states[i] for i in order], labels=[labels[i] for i in order])
    # jitter the times so that temporal methods have something to work with
    for e in es.episodes:
        dt = np.cumsum(rng.exponential(5.0, len(e)))
        e.times = pd.Timestamp("2020-01-01") + pd.to_timedelta(dt - dt[0], unit="s")
    return es


def _read(path, **kw) -> pd.DataFrame:
    path = str(path)
    if path.endswith((".xlsx", ".xls")):
        return pd.read_excel(path, **kw)
    return pd.read_csv(path, **kw)


def load_tep_alarms(path, *, time="Time", alarm="Alarm", event="Event", scenario="Scenario", **kw) -> AlarmLog:
    """Read the Tennessee-Eastman-Process alarm management dataset.

    The dataset of Manca (IEEE DataPort, doi:10.21227/326k-qr90; Manca &
    Fay, IEEE Access 2021) is not redistributable and must be downloaded by
    the user. Its alarm files list alarm transitions (activation and return to
    normal) per simulated scenario; the column names can be mapped with the
    keyword arguments. Activation/return rows are turned into intervals with
    :meth:`AlarmLog.from_transitions`, and the scenario becomes the ``fault``
    column, so floods can be classified against the induced disturbance.

    Parameters
    ----------
    path : str or path-like
        CSV or Excel file of the alarm data.
    time, alarm, event, scenario : str
        Column names of the timestamp, the alarm id, the transition type and
        the scenario (disturbance) label.
    """
    df = _read(path, **kw)
    keep = [scenario] if scenario in df else []
    log = AlarmLog.from_transitions(df, time=time, alarm=alarm, event=event,
                                    activate=("ALM", "ALARM", "ACT", "ON", "1", "TRUE", "COME", "RAISED"),
                                    clear=("RTN", "NORMAL", "CLR", "OFF", "0", "FALSE", "GO", "CLEARED"),
                                    keep=keep)
    if scenario in df:
        log = log.assign(fault=log["scenario"] if "scenario" in log.columns else log[scenario])
    return log


def load_vam_floods(path, *, sequence="SequenceID", time="Time", alarm="Alarm", label="RootCause",
                    **kw) -> EpisodeSet:
    """Read the VAM alarm-flood sequence dataset (Chen & Hu, IEEE DataPort, doi:10.21227/031m-r471).

    The dataset holds historical alarm floods of a vinyl-acetate-monomer
    simulation with their root causes; it must be downloaded by the user. The
    file is read as a long table (one alarm per row) and grouped into an
    :class:`EpisodeSet` labelled with the root cause. Column names are mapped
    with the keyword arguments.
    """
    df = _read(path, **kw)
    df = df.rename(columns={time: "start", alarm: "alarm"})
    df["start"] = pd.to_datetime(df["start"], errors="coerce") if not pd.api.types.is_numeric_dtype(df["start"]) \
        else pd.to_datetime(df["start"], unit="s")
    df["end"] = pd.NaT
    return EpisodeSet.from_frame(df, by=sequence, label=label if label in df else None)


def load_swat(path, *, time="Timestamp", label="Normal/Attack", thresholds: dict | None = None,
              quantile: float = 0.05, columns=None, **kw):
    """Read the SWaT testbed data and turn it into an alarm log (thesis, ch. 4).

    The Secure Water Treatment dataset (iTrust, SUTD) is available on request
    from the owners. As in the thesis, sensor values below the lower or above
    the upper ``quantile`` of the operating range become ``LO``/``HI`` events
    and binary actuator signals become ON/OFF events.

    Returns
    -------
    X : DataFrame
        The process data.
    log : AlarmLog
        Events of the sensors and actuators.
    """
    df = _read(path, **kw)
    df.columns = [c.strip() for c in df.columns]
    df[time] = pd.to_datetime(df[time].astype(str).str.strip(), dayfirst=True, errors="coerce")
    X = df.set_index(time).drop(columns=[label], errors="ignore")
    X = X[columns] if columns is not None else X.select_dtypes("number")
    limits = {}
    for c in X.columns:
        x = X[c].to_numpy(dtype=float)
        uniq = np.unique(x[~np.isnan(x)])
        if len(uniq) <= 3:  # actuator
            limits[c] = {"ON": (uniq.min() + uniq.max()) / 2}
        else:
            lo, hi = np.nanquantile(x, [quantile, 1 - quantile])
            limits[c] = (thresholds or {}).get(c, {"LO": lo, "HI": hi})
    lim2 = {c: {("HI" if k == "ON" else k): v for k, v in d.items()} for c, d in limits.items()}
    log = AlarmLog.from_timeseries(X, lim2)
    df_log = log.to_frame()
    act = df_log["tag"].isin([c for c, d in limits.items() if "ON" in d])
    df_log.loc[act, "condition"] = "ON"
    df_log.loc[act, "alarm"] = df_log.loc[act, "tag"] + ".ON"
    df_log.loc[act, "kind"] = "event"
    return X, AlarmLog(df_log)


_VAM_ATTR = {1: "LA", 2: "LW", 3: "N", 4: "HW", 5: "HA"}


def load_vam_sequences(dataset: str = "B", relations: bool = False, n_events: int | None = None,
                       keep_empty: bool = True) -> EpisodeSet:
    """Alarm sequences of the vinyl-acetate benchmark of Dörgő, Pigler & Abonyi (J. Chemometrics, 2018).

    2200 multi-temporal sequences that follow eleven controller faults (200
    each) of the simulated vinyl-acetate monomer process, in the three
    encodings of the paper:

    * ``"A"`` -- low and high alarms (two states per process variable);
    * ``"B"`` -- alarms and warnings (four states);
    * ``"C"`` -- as B, with the normal range as a fifth state.

    States are named ``PV<k>.<LA|LW|N|HW|HA>``. With ``relations=True`` the
    temporal predicate that links consecutive events is kept as a symbol of
    its own between them (``R1``, ``R2``, ``R4``: the codes of the original
    files), which is the "with temporal relations" (``/1``) variant of the
    paper; the default is the ``/2`` variant without them. ``n_events``
    truncates the sequences to their first events. The labels are the
    numbers of the faulty control loops. Some faults raise no event at all in
    some operating states (83 sequences of dataset B); these sequences
    consist of the single state ``"none"`` unless ``keep_empty=False``.

    Examples
    --------
    >>> eps = load_vam_sequences("B")
    >>> len(eps), len(set(eps.labels)), eps[0].states[:3]
    (2200, 11, ['PV16.HA', 'PV3.LA', 'PV16.LA'])
    >>> load_vam_sequences("B", relations=True, n_events=2)[0].states
    ['PV16.HA', 'R4', 'PV3.LA']
    """
    path = resources.files("alarmkit.datasets") / "data" / "vam_sequences.csv.gz"
    with resources.as_file(path) as p:
        df = pd.read_csv(p)
    df = df[df["dataset"] == str(dataset).upper()]
    if df.empty:
        raise ValueError("dataset must be 'A', 'B' or 'C'")
    seqs, labels = [], []
    for codes, fault in zip(df["codes"], df["fault"]):
        if not isinstance(codes, str):
            if keep_empty:
                seqs.append(["none"])
                labels.append(int(fault))
            continue
        labels.append(int(fault))
        c = [int(v) for v in codes.split()]
        events, rels = c[::2], c[1::2]
        if n_events is not None:
            events, rels = events[:n_events], rels[:max(n_events - 1, 0)]
        names = [f"PV{v // 10}.{_VAM_ATTR[v % 10]}" for v in events]
        if relations:
            out = [names[0]]
            for r, nm in zip(rels, names[1:]):
                out += [f"R{-r}", nm]
            names = out
        seqs.append(names)
    return EpisodeSet.from_sequences(seqs, labels=labels)
