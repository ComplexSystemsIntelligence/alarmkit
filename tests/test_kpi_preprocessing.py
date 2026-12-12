import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline

from alarmkit import AlarmLog, kpi
from alarmkit.preprocessing import (
    BagOfAlarms,
    ChatterFilter,
    Deduplicator,
    DelayTimerFilter,
    DurationFilter,
    EpisodeFeatures,
    FirstAlarmsEncoder,
    FloodSegmenter,
    MaxMinWindowFeatures,
    RollingFeatures,
    SequenceVectorizer,
    TraceSegmenter,
    extrema_dataset,
)


def chattering_log():
    t = np.r_[np.arange(0, 600, 10), [5000, 9000]]
    df = pd.DataFrame({"alarm": "A.HI", "start": t, "end": t + 4})
    other = pd.DataFrame({"alarm": "B.LO", "start": [100, 4000], "end": [400, 4300]})
    return AlarmLog(pd.concat([df, other]))


def test_chatter_index_and_filter():
    log = chattering_log()
    ci = kpi.chatter_index(log)
    assert ci["A.HI"] > 0.05 > ci["B.LO"]
    f = ChatterFilter(tau=1200).fit(log)
    assert "A.HI" in f.thresholds_
    out = f.transform(log)
    assert len(out.filter(alarms=["A.HI"])) < len(log.filter(alarms=["A.HI"]))
    assert len(out.filter(alarms=["B.LO"])) == 2
    merged = ChatterFilter(method="merge", merge_gap=20).fit_transform(log)
    assert len(merged.filter(alarms=["A.HI"])) == 3


def test_duration_and_delay_filters():
    log = chattering_log()
    assert len(DurationFilter(min_duration=5).fit_transform(log).filter(alarms=["A.HI"])) == 0
    d = DelayTimerFilter(on_delay=5).fit_transform(log)
    assert len(d.filter(alarms=["A.HI"])) == 0 and len(d.filter(alarms=["B.LO"])) == 2
    assert len(Deduplicator(window=60).fit_transform(log).filter(alarms=["A.HI"])) == 11


def test_pipeline_of_log_transformers(plant):
    pipe = make_pipeline(ChatterFilter(), DurationFilter(), TraceSegmenter(gap="60s"))
    out = pipe.fit_transform(plant.log)
    assert "trace" in out.columns
    assert len(out) < len(plant.log)


def test_flood_segmenter(plant):
    out = FloodSegmenter().fit_transform(plant.log)
    assert "flood" in out.columns


def test_load_metrics_and_benchmark(plant):
    m = kpi.load_metrics(plant.log, by="console")
    assert m["avg_per_10min"] > 0
    b = kpi.isa_benchmark(plant.log, by="console")
    assert set(b["status"]) <= {"ok", "above target", "action"}
    assert kpi.eemua_level(0.5, 5) == "predictive"


def test_kpi_report_categories(plant):
    rep = kpi.KPIReport(plant.log, mad=plant.mad, running=plant.mad, by="console")
    cats = set(rep.to_frame()["category"])
    assert cats == {"load", "diagnostic", "deployment", "scaling", "audit", "design", "operator"}
    assert rep.results["audit"]["n_deviations"] == 0
    cmp = rep.compare(rep)
    assert "change_pct" in cmp


def test_top_bad_actors_and_stale(plant):
    t = kpi.top_bad_actors(plant.log, 5)
    assert t["cumulative"].is_monotonic_increasing
    st = kpi.stale_alarms(plant.log, "6h")
    assert (st["duration"] > pd.Timedelta("6h")).all()


def test_vectorizers(sequences):
    X = BagOfAlarms(binary=True).fit_transform(sequences)
    assert X.shape[0] == len(sequences) and X.max() == 1
    S = SequenceVectorizer(ngram_range=(2, 2)).fit(sequences)
    assert all(">" in n for n in S.get_feature_names_out())
    F = FirstAlarmsEncoder(k=2).fit(sequences).transform(sequences)
    assert (F.sum(1) == 2).all()
    E = EpisodeFeatures(coactivation=False).fit(sequences).transform(sequences)
    assert E.shape[0] == len(sequences)


def test_window_features():
    X = pd.DataFrame({"a": np.arange(10.0), "b": -np.arange(10.0)})
    F = MaxMinWindowFeatures(3).fit_transform(X)
    assert F.shape == (10, 4) and F[5, 0] == 5 and F[5, 2] == 3
    R = RollingFeatures(3).fit_transform(X)
    assert R.shape[1] == 12


def test_extrema_dataset():
    X = pd.DataFrame({"a": np.r_[np.zeros(300), np.ones(20) * 5, np.zeros(300)]})
    y = np.r_[np.zeros(300, int), np.ones(20, int), np.zeros(300, int)]
    S, lab = extrema_dataset(X, y, normal_window=50)
    assert (lab == 1).sum() == 1 and S.loc[lab == 1, "max(a)"].iloc[0] == 5
