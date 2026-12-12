import numpy as np
import pandas as pd
import pytest
from sklearn.base import clone
from sklearn.model_selection import cross_val_score

import alarmkit as ak
from alarmkit import AlarmLog
from alarmkit.causality import PropagationNetwork, follow_counts, transfer_entropy, transfer_entropy_matrix
from alarmkit.correlation import (
    AlarmClusterer,
    alarm_similarity,
    binary_similarity,
    correlation_delays,
    first_out_alarms,
    lagged_correlation,
    redundant_pairs,
)
from alarmkit.design import (
    AlarmLimitTree,
    ModeBasedLimits,
    PCAAlarm,
    design_alarm,
    detection_delays,
    evaluate_alarm,
    far_mar,
    markov_performance,
    optimal_limit,
)
from alarmkit.diagnosis import (
    AlarmFaultClassifier,
    EmbeddingAnalysis,
    alarm_importance,
    fault_complexity,
    fault_similarity,
    first_alarm_types,
)
from alarmkit.floods import (
    EarlyFloodClassifier,
    FloodClassifier,
    FloodClusterer,
    align,
    consensus_pattern,
    detect_floods,
    flood_episodes,
    flood_itemsets,
    similarity_matrix,
    smith_waterman,
)
from alarmkit.patterns import (
    HierarchicalTemporalMiner,
    MultiTemporalMiner,
    SuppressionRules,
    add_fault_events,
    characteristic_patterns,
    compress,
)
from alarmkit.prediction import (
    AlarmForecaster,
    LSTMSequenceClassifier,
    NextAlarmPredictor,
    ProgressionPredictor,
    next_event_dataset,
    top_k_accuracy,
)


# ---------------------------------------------------------------- design
def test_far_mar_and_markov():
    rng = np.random.default_rng(0)
    n, a = rng.normal(0, 1, 5000), rng.normal(3, 1, 5000)
    f, m = far_mar(n, a, 1.5)
    assert 0.05 < f < 0.09 and 0.05 < m < 0.09
    lim = optimal_limit(n, a)
    assert 1.2 < lim < 1.8
    r1 = evaluate_alarm(n, a, 1.5)
    r3 = evaluate_alarm(n, a, 1.5, on_delay=3)
    assert r3["far"] < r1["far"] and r3["edd"] > r1["edd"]
    rd = evaluate_alarm(n, a, 1.5, deadband=0.5)
    assert rd["mar"] < r1["mar"]
    emp = evaluate_alarm(n, [a[:200], a[200:400]], 1.5, method="empirical")
    assert emp["detected"] == 1.0
    g = design_alarm(n, a, deadbands=(0, 0.5), on_delays=(1, 2))
    assert g["cost"].is_monotonic_increasing


def test_markov_delay_limits():
    r = markov_performance(0.0, 1.0, 1.0, 0.0, on_delay=3, off_delay=1)
    assert r["far"] == pytest.approx(0.0, abs=1e-9) and r["edd"] == pytest.approx(3.0)


def test_alarm_limit_tree_and_identification(plant):
    from alarmkit.preprocessing import extrema_dataset

    S, y = extrema_dataset(plant.X, plant.labels.to_numpy(), horizon=120, normal_window=120)
    tree = AlarmLimitTree(max_depth=5).fit(S, y)
    assert tree.n_alarms_ >= 1
    assert set(tree.alarm_limits_["condition"]) <= {"HI", "LO"}
    assert "class" in tree.rules()
    mad = tree.to_mad()
    assert len(mad) == tree.n_alarms_
    pred = tree.identify(plant.X.iloc[:2000], window=60)
    assert len(pred) == 2000
    assert len(clone(tree).get_params()) > 0


def test_pca_alarm(plant):
    normal = plant.X[plant.labels == 0].iloc[:5000]
    m = PCAAlarm(0.9, 0.99).fit(normal)
    p = m.predict(normal)
    assert p.mean() < 0.1
    lg = m.to_log(plant.X.iloc[:3000])
    assert isinstance(lg, AlarmLog)


def test_mode_based_limits(plant):
    X = plant.X.iloc[:20000][["FT.F", "MX.F"]]
    mb = ModeBasedLimits().fit(X, plant.modes.iloc[:20000])
    lg = mb.apply(X, plant.modes.iloc[:20000])
    assert isinstance(lg, AlarmLog)


def test_detection_delays(plant):
    d = detection_delays(plant.log, plant.faults)
    assert len(d) == len(plant.faults)


# ---------------------------------------------------------------- correlation & causality
def test_binary_similarity_bounds():
    B = pd.DataFrame(np.random.default_rng(0).integers(0, 2, (200, 5)), columns=list("abcde"))
    for m in ak.correlation.SIMILARITY_MEASURES:
        S = binary_similarity(B, m)
        assert S.shape == (5, 5)
        assert np.allclose(np.diag(S), 1)


def test_similarity_clustering(plant):
    S = alarm_similarity(plant.log, min_count=5, default_duration="1min")
    assert (S.to_numpy() <= 1 + 1e-9).all()
    cl = AlarmClusterer(threshold=0.3).fit(plant.log)
    assert len(cl.labels_) == len(cl.similarity_)
    rp = redundant_pairs(plant.log, threshold=0.5, min_count=5, default_duration="1min")
    assert {"a", "b", "similarity"} <= set(rp.columns)


def test_lagged_correlation():
    t = np.arange(0, 3000, 50)
    log = AlarmLog(pd.DataFrame({"alarm": ["a"] * len(t) + ["b"] * len(t), "start": np.r_[t, t + 20]}))
    c = lagged_correlation(log, "a", "b", freq="10s", max_lag=5)
    assert c.idxmax() == 2
    cd = correlation_delays(log, ["a", "b"], freq="10s", max_lag=5)
    assert cd.iloc[0]["lag_bins"] in (2, -2)


def test_transfer_entropy_direction():
    rng = np.random.default_rng(1)
    x = rng.integers(0, 2, 3000)
    y = np.r_[0, x[:-1]]
    assert transfer_entropy(x, y) > transfer_entropy(y, x)


def test_te_matrix(plant):
    tem = transfer_entropy_matrix(plant.log.filter(alarms=plant.log.alarms_only().alarms[:4]), freq="30s",
                                  n_surrogates=3)
    assert "p_value" in tem


def test_propagation_network(plant):
    net = PropagationNetwork(window="2min", hierarchy=plant.hierarchy, level="punit", min_count=2,
                             self_loops=True).fit(plant.log)
    c = net.centrality()
    assert {"pagerank", "betweenness"} <= set(c.columns)
    M = net.matrix("directionality")
    assert np.allclose(M.to_numpy(), -M.to_numpy().T, atol=1e-9)
    pairs, singles = follow_counts(plant.log.segment("60s"), "60s")
    assert sum(singles.values()) > 0


def test_first_out(sequences):
    fo = first_out_alarms(sequences)
    assert "label_purity" in fo


# ---------------------------------------------------------------- patterns
def test_multi_temporal_miner_relations():
    df = pd.DataFrame({"alarm": ["a", "b", "c", "a", "b", "c"], "start": [0, 1, 20, 100, 101, 120],
                       "end": [10, 5, 30, 110, 105, 130]})
    m = MultiTemporalMiner(window=15, min_support=0.5, min_confidence=0.5).fit(AlarmLog(df))
    pats = set(m.patterns_["pattern"])
    assert "a -D-> b" in pats and "a -D-> b -B-> c" in pats
    row = m.patterns_.set_index("pattern").loc["a -D-> b -B-> c"]
    assert row["count"] == 2 and row["transition_confidence"] == 1.0
    assert len(m.instance_times(("a", "b"), ("D",))) == 2
    assert not m.pair_support().empty


def test_anti_monotone_support(plant):
    m = MultiTemporalMiner(window="5min", min_support=0.02, min_confidence=0.0, max_length=3,
                           max_duration=3600).fit(plant.log.alarms_only())
    cnt = {(st, rs): c for st, rs, c in zip(m.patterns_["states"], m.patterns_["relations"], m.patterns_["count"])}
    for (st, rs), c in cnt.items():
        if len(rs):
            assert c <= cnt[(st[:-1], rs[:-1])]


def test_suppression_rules(plant):
    miner = MultiTemporalMiner(window="5min", min_support=0.02, min_confidence=0.0, max_length=3, max_duration=3600)
    rules = SuppressionRules(min_confidence=0.7, miner=miner).fit(plant.log.alarms_only())
    out = rules.apply(plant.log)
    assert "suppressed" in out.columns
    rep = rules.report(plant.log)
    if len(rep):
        assert ((rep["ratio"] >= 0) & (rep["ratio"] <= 1)).all()
    rules.approve([0])
    assert (rules.rules_["review"] == "approved").sum() <= 1


def test_fault_events_and_complexity(plant):
    log = add_fault_events(plant.log.alarms_only(), plant.faults)
    m = MultiTemporalMiner(window="10min", min_support=0.0, min_count=2, min_confidence=0.1, max_length=2,
                           start_states=[f"F{i}" for i in range(1, 12)], max_duration=3600).fit(log)
    fc = fault_complexity(m.patterns_, [f"F{i}" for i in range(1, 12)])
    assert len(fc) == 11


def test_hierarchical_miner(plant):
    hm = HierarchicalTemporalMiner(plant.hierarchy, levels=("area", "punit", "alarm"), window="60s",
                                   min_count=3, min_support=0.0, min_confidence=0.0, max_length=2,
                                   max_duration=3600).fit(plant.log.alarms_only())
    assert set(hm.patterns_) == {"area", "punit", "alarm"}
    cr = hm.crossings("alarm", "punit")
    assert isinstance(cr, pd.DataFrame)


def test_compress():
    comp, g = compress([list("abcabcabc"), list("xabcx")])
    assert any(v == ("a", "b", "c") for v in g.values())
    cp = characteristic_patterns([list("abcabcabc"), list("xabcx")])
    assert cp["length"].max() >= 3


# ---------------------------------------------------------------- floods
def test_smith_waterman_properties():
    a, b = list("abcde"), list("xxabcyy")
    assert smith_waterman(a, b) == smith_waterman(b, a) == 3.0
    s, pairs = align(a, b)
    assert s == 3.0 and len(pairs) == 3
    S = similarity_matrix([a, b, a], method="sw")
    assert np.allclose(S, S.T) and S[0, 2] == 1.0


def test_flood_pipeline(plant):
    fl = detect_floods(plant.log)
    es = flood_episodes(plant.log, fl, label="fault_id", unique=True)
    assert len(es) == len(fl)
    if len(es) >= 4:
        cl = FloodClusterer(n_clusters=2).fit(es)
        assert len(cl.labels_) == len(es)
        consensus_pattern(es[:3])
        it = flood_itemsets(es, min_support=0.3)
        assert "support" in it


def test_flood_classifier(sequences):
    clf = FloodClassifier(n_neighbors=3).fit(sequences[:90], sequences.labels[:90])
    assert clf.score(sequences[90:], sequences.labels[90:]) > 0.7
    open_set = FloodClassifier(unknown_threshold=0.99).fit(sequences[:90], sequences.labels[:90])
    assert "unknown" in set(open_set.predict(sequences[90:]))
    early = EarlyFloodClassifier().fit(sequences[:90], sequences.labels[:90])
    cur = early.accuracy_curve(sequences[90:], sequences.labels[90:], n_alarms=[1, 3, 8])
    assert cur["accuracy"].iloc[-1] >= cur["accuracy"].iloc[0] - 0.1


# ---------------------------------------------------------------- prediction
def test_next_alarm_predictor(sequences):
    X, y = next_event_dataset(sequences)
    m = NextAlarmPredictor(max_order=2).fit(sequences[:80])
    assert np.allclose(m.predict_proba(X[:5]).sum(1), 1)
    assert top_k_accuracy(m, X, y, 3) >= top_k_accuracy(m, X, y, 1)


def test_progression_predictor(sequences):
    p = ProgressionPredictor().fit(sequences[:80])
    cont = p.continuation(sequences[100].states[:3])
    assert {"step", "alarm", "probability"} <= set(cont.columns)
    X, y = next_event_dataset(sequences[80:], dedupe=True)
    assert p.score(X, y) > 0.2


def test_lstm_classifier_and_embedding(sequences):
    m = LSTMSequenceClassifier(epochs=30, n_units=12, validation_fraction=0.2, random_state=0)
    m.fit(sequences[:90], sequences.labels[:90])
    assert m.score(sequences[90:], sequences.labels[90:]) > 0.7
    ea = EmbeddingAnalysis(m)
    pc = ea.embedding_pca()
    assert {"PC1", "PC2", "T2"} <= set(pc.columns)
    scores, eig = ea.activity_pca(sequences[90:], sequences.labels[90:])
    assert len(scores) == 30 and (np.diff(eig) <= 1e-12).all()
    assert ea.similarity().shape[0] == len(m.states_)


def test_alarm_forecaster(plant):
    X = plant.X.iloc[: 40000]
    lg = plant.log.filter(end=X.index[-1])
    f = AlarmForecaster(alarms=["R.T.HI", "R.T.HH"], horizon="10min", step=10).fit(X, lg)
    r = f.evaluate(X, lg)
    assert 0 <= r["precision"] <= 1


# ---------------------------------------------------------------- diagnosis
def test_fault_classifier_cv(sequences):
    clf = AlarmFaultClassifier()
    s = cross_val_score(clf, sequences.sequences, np.array(sequences.labels), cv=3)
    assert s.mean() > 0.7
    clf.fit(sequences, sequences.labels)
    assert len(clf.feature_importance()) > 0
    imp = alarm_importance(clf, sequences[:40], sequences.labels[:40], alarms=sequences.alphabet[:5])
    assert len(imp) == 5


def test_fault_similarity(sequences):
    S = fault_similarity(sequences)
    assert np.allclose(np.diag(S), 1)
    ft = first_alarm_types(sequences)
    assert len(ft) == 4


def test_vam_sequences_and_scenarios():
    import alarmkit as ak
    from alarmkit.prediction import event_tree, predict_sequence, sequence_metrics

    eps = ak.datasets.load_vam_sequences("A", relations=True, n_events=3)
    assert len(eps) == 2200 and len(set(eps.labels)) == 11
    assert max(len(e.states) for e in eps) <= 5
    assert len(ak.datasets.load_vam_sequences("B", keep_empty=False)) == 2200 - 83
    m = ak.NextAlarmPredictor(max_order=2, backoff=0.0).fit([["a", "b", "c"]] * 4 + [["a", "b", "d"]])
    assert [e for e, _ in predict_sequence(m, ["a"], 2)] == ["b", "c"]
    t = event_tree(m, ["a", "b"], depth=1, min_probability=0.05)
    assert abs(t["probability"].sum() - 1) < 0.2 and set(t["event"]) == {"c", "d"}
    assert sequence_metrics([["b", "c"]], [["b", "c"]]) == {"s1": 1.0, "overlap": 1.0, "edit_similarity": 1.0}


def test_hmi_partition_embedding_granger():
    import numpy as np
    import pandas as pd

    import alarmkit as ak
    from alarmkit.hmi import display_coefficient, transition_graph, workflow_displays

    seqs = [["a", "b", "c"]] * 6 + [["x", "y", "z"]] * 6 + [["c", "x"]]
    G = transition_graph(seqs)
    good, _ = display_coefficient(G, {"a": 1, "b": 1, "c": 1, "x": 2, "y": 2, "z": 2})
    bad, _ = display_coefficient(G, {"a": 1, "b": 2, "c": 1, "x": 2, "y": 1, "z": 2})
    assert good < bad
    d = ak.DisplayDesigner(max_events=3, min_events=1).fit(seqs)
    assert d.displays_["events"].max() <= 3
    cmp = d.compare({"a": 1, "b": 2, "c": 1, "x": 2, "y": 1, "z": 2}, [["a", "b", "c"]])
    assert cmp.loc["displays_per_workflow", "proposed"] == 1
    assert workflow_displays([["a", "x"]], d.display_of_)["n_displays"].iloc[0] == 2
    table, parts = ak.patterns.partition_log(seqs, min_count=3, min_event_share=0.5)
    assert table["traces"].max() == 6 and all(len(v) == r for v, r in zip(parts.values(), table["traces"]))
    from alarmkit.operator import process_map, process_model_metrics

    mm = process_model_metrics(process_map(ak.EpisodeSet.from_sequences(seqs), min_count=1), seqs)
    assert 0 < mm["definitive_index"] < 1
    e = ak.correlation.AlarmEmbedding(n_components=4, window=1, min_count=1).fit(seqs)
    assert e.transform(seqs).shape == (13, 4)
    rng = np.random.default_rng(1)
    x = rng.normal(size=400)
    X = pd.DataFrame({"x": x, "y": np.r_[0, x[:-1]] + 0.1 * rng.normal(size=400)})
    g = ak.causality.granger_matrix(X)
    assert g.iloc[0]["source"] == "x" and bool(g.iloc[0]["significant"])
    log = ak.AlarmLog(pd.DataFrame({"alarm": ["a", "b", "a", "b"], "start": pd.to_datetime(
        ["2024-01-01 00:00", "2024-01-01 00:01", "2024-01-01 01:00", "2024-01-01 01:02"])}))
    tt = ak.patterns.transition_times(log, "a", "b", window="10min")
    assert tt.tolist() == [60.0, 120.0] and tt.attrs["followed"] == 1.0
    fl = ak.EpisodeSet.from_sequences([["a", "b"], ["a", "c"], ["a", "b"]])
    S = ak.floods.similarity_matrix(fl, method="tfidf")
    assert S[0, 2] > 0.99 and S[0, 1] < S[0, 2]
