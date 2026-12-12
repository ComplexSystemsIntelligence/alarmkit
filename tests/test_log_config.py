import numpy as np
import pandas as pd
import pytest

from alarmkit import AlarmLog, EpisodeSet, MasterAlarmDatabase, PlantHierarchy
from alarmkit.config import priority_from_matrix
from alarmkit.log import alarm_state


def test_alarm_log_construction(toy_log):
    assert len(toy_log) == 7
    assert toy_log.alarms == ["P2.LO", "T1.HI", "V9"]
    assert toy_log.to_frame()["start"].is_monotonic_increasing
    assert len(toy_log.alarms_only()) == 6
    assert len(toy_log.actions()) == 1
    assert "AlarmLog(" in repr(toy_log)


def test_column_mapping_and_numeric_times():
    df = pd.DataFrame({"Tag": ["A", "B"], "When": [10, 20]})
    log = AlarmLog(df, tag="Tag", start="When")
    assert log.alarms == ["A", "B"]
    assert log.start_time == pd.Timestamp(10, unit="s")


def test_missing_start_raises():
    with pytest.raises(ValueError):
        AlarmLog(pd.DataFrame({"alarm": ["a"]}))


def test_filter_and_immutability(toy_log):
    f = toy_log.filter(alarms=["T1.HI"], start=pd.Timestamp(50, unit="s"))
    assert len(f) == 3
    assert len(toy_log) == 7  # unchanged


def test_binary_matrix_modes(toy_log):
    B = toy_log.to_binary("10s", mode="activation")
    assert B.sum().sum() == 6  # two activations of T1.HI fall into one bin
    A = toy_log.to_binary("1s", mode="active", alarms=["T1.HI"])
    assert A["T1.HI"].iloc[0:3].tolist() == [1, 1, 1]


def test_counts(toy_log):
    c = toy_log.counts("100s")
    assert c.sum() == 7


def test_segment_traces(toy_log):
    es = toy_log.segment(gap=30)
    assert len(es) == 3
    assert es[0].states == ["T1.HI", "P2.LO"]
    es2 = toy_log.segment(gap=30, normal_start="NORMAL")
    assert es2[0].states[0] == "NORMAL"


def test_from_transitions():
    tr = pd.DataFrame({"time": [0, 5, 20, 22, 40], "alarm": ["T", "T", "T", "T", "T"],
                       "event": ["ALM", "ACK", "RTN", "ALM", "RTN"]})
    log = AlarmLog.from_transitions(tr)
    df = log.to_frame()
    assert len(df) == 2
    assert (df["end"] - df["start"]).dt.total_seconds().tolist() == [20.0, 18.0]
    assert (df["ack"].iloc[0] - df["start"].iloc[0]).total_seconds() == 5


def test_alarm_state_delays_and_deadband():
    x = np.array([0, 2, 2, 0.9, 2, 0, 0, 0])
    assert alarm_state(x, 1.0).tolist() == [0, 1, 1, 0, 1, 0, 0, 0]
    assert alarm_state(x, 1.0, deadband=0.2).tolist() == [0, 1, 1, 1, 1, 0, 0, 0]
    assert alarm_state(x, 1.0, on_delay=2).tolist() == [0, 0, 1, 0, 0, 0, 0, 0]
    assert alarm_state(x, 1.0, off_delay=2).tolist() == [0, 1, 1, 1, 1, 1, 0, 0]
    assert alarm_state(-x, -1.0, high=False).tolist() == [0, 1, 1, 0, 1, 0, 0, 0]


def test_from_timeseries_and_mad():
    idx = pd.date_range("2024-01-01", periods=10, freq="1min")
    X = pd.DataFrame({"T": [0, 0, 5, 5, 0, 0, 5, 0, 0, 0], "P": 0.0}, index=idx)
    log = AlarmLog.from_timeseries(X, {"T": {"HI": 1.0}})
    assert len(log) == 2
    mad = MasterAlarmDatabase.from_limits({"T": {"HI": 1.0}}, on_delay=2)
    assert len(mad.apply(X)) == 1
    run = mad.update("T.HI", limit=2.0)
    aud = mad.audit(run)
    assert aud["attribute"].tolist() == ["limit"]


def test_mad_from_normal_operation():
    rng = np.random.default_rng(0)
    X = pd.DataFrame({"a": rng.normal(0, 1, 1000)})
    mad = MasterAlarmDatabase.from_normal_operation(X, quantile=0.99)
    lim = mad.limits()["a"]
    assert lim["HI"] > 2 and lim["LO"] < -2


def test_priority_matrix():
    assert priority_from_matrix("severe", 2) == 1
    assert priority_from_matrix("major", 20) == 3 or priority_from_matrix("major", 20) == 2


def test_hierarchy_roll_up(toy_log):
    h = PlantHierarchy({"T1": ("A", "R"), "P2": ("A", "C"), "V9": ("B", "V")}, levels=["area", "punit"])
    up = h.roll_up(toy_log, "area")
    assert set(up.alarms_only().alarms) == {"A"}
    ann = h.annotate(toy_log)
    assert "punit" in ann.columns


def test_episode_set_basics():
    es = EpisodeSet.from_sequences([["a", "b", "a"], ["c"]], labels=[1, 2])
    assert es.lengths().tolist() == [3, 1]
    assert es[0].unique().states == ["a", "b"]
    assert len(es.filter(min_length=2)) == 1
    assert len(es.to_log()) == 4
