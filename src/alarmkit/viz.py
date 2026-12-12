"""Static figures of alarm management (matplotlib).

Every function draws into an ``ax`` (created when missing) and returns it.
Colours follow the house style of the toolbox series: Pannon blue for
structure and the colour-blind safe Okabe–Ito palette for data.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from matplotlib.patches import Patch

from .log import AlarmLog

__all__ = ["PALETTE", "BRAND", "plot_timeline", "plot_alarm_rate", "plot_hdap", "plot_pareto", "plot_eemua",
           "plot_priority", "plot_run_lengths", "plot_chatter", "plot_durations", "plot_similarity_map",
           "plot_dendrogram", "plot_sunburst", "plot_network", "plot_parallel_sequences", "plot_heatmap",
           "plot_far_mar", "plot_limits", "plot_alignment", "plot_confusion", "plot_embedding", "plot_suppression",
           "plot_fault_complexity", "plot_drift", "plot_risk", "plot_accuracy_curve", "plot_kpi_dashboard",
           "plot_process", "plot_alarm_tree", "plot_event_tree", "plot_display_matrix"]

BRAND = "#285780"
INK = "#1F2A36"
GRAY = "#6B7785"
PALETTE = ["#0072B2", "#D55E00", "#009E73", "#E69F00", "#CC79A7", "#56B4E9", "#F0E442", "#6B7785"]
SEQ = LinearSegmentedColormap.from_list("ak_seq", ["#F4F6F8", "#9CC3E6", "#285780", "#14304A"])
DIV = LinearSegmentedColormap.from_list("ak_div", ["#D55E00", "#F4F6F8", "#0072B2"])


def _ax(ax, figsize=(8, 4)):
    if ax is None:
        _, ax = plt.subplots(figsize=figsize)
    return ax


def _dateaxis(ax):
    import matplotlib.dates as mdates

    loc = mdates.AutoDateLocator(minticks=3, maxticks=8)
    ax.xaxis.set_major_locator(loc)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(loc))
    return ax


def _clean(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    return ax


def plot_timeline(log: AlarmLog, alarms=None, start=None, end=None, ax=None, color_by: str = "kind",
                  max_states: int = 40, min_width: float = 20.0):
    """Gantt chart of annunciations: one row per state, actions as diamonds."""
    lg = log.filter(start=start, end=end)
    if alarms is not None:
        lg = lg.filter(alarms=alarms)
    df = lg.to_frame()
    order = list(dict.fromkeys(df["alarm"]))[:max_states] if alarms is None else list(alarms)
    df = df[df["alarm"].isin(order)]
    ax = _ax(ax, (9, max(2.5, 0.22 * len(order) + 1)))
    y = {a: i for i, a in enumerate(order)}
    if color_by in df:
        v = df[color_by]
        if pd.api.types.is_numeric_dtype(v):
            v = v.map(lambda z: "" if pd.isna(z) else (str(int(z)) if float(z).is_integer() else str(z)))
        vals = v.astype(str).replace({"": "–", "nan": "–"})
    else:
        vals = pd.Series("alarm", index=df.index)
    cats = sorted(dict.fromkeys(vals), key=str)
    col = {c: PALETTE[i % len(PALETTE)] for i, c in enumerate(cats)}
    t0 = df["start"].min() if len(df) else pd.Timestamp(0)
    for (_, r), v in zip(df.iterrows(), vals):
        s = (r["start"] - t0).total_seconds() / 60
        if r["kind"] == "action":
            ax.plot(s, y[r["alarm"]], marker="D", ms=5, color=PALETTE[1], zorder=3)
            continue
        e = (r["end"] - t0).total_seconds() / 60 if pd.notna(r["end"]) else s + min_width / 60
        ax.barh(y[r["alarm"]], max(e - s, min_width / 60), left=s, height=0.6, color=col[v], edgecolor="none")
    ax.set_yticks(range(len(order)), order, fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel("minutes" if t0.year == 1970 else f"minutes from {t0:%Y-%m-%d %H:%M}")
    if len(cats) > 1:
        title = color_by if color_by in df else None
        ax.legend(handles=[Patch(color=col[c], label=c) for c in cats if c != "–"], fontsize=7, frameon=False,
                  loc="lower right", title=title, title_fontsize=7)
    return _clean(ax)


def plot_alarm_rate(log: AlarmLog, freq="10min", threshold: float | None = 10, target: float | None = 1,
                    by: str | None = None, ax=None):
    """Annunciated alarms per time bin, with the flood threshold and the ISA target."""
    from .kpi import alarm_rate

    ax = _ax(ax, (9, 3))
    r = alarm_rate(log, freq, by=by)
    if isinstance(r, pd.DataFrame):
        for i, c in enumerate(r.columns):
            ax.plot(r.index, r[c], lw=0.8, color=PALETTE[i % len(PALETTE)], label=str(c))
        ax.legend(fontsize=7, frameon=False)
    else:
        ax.fill_between(r.index, r.to_numpy(), step="post", color=BRAND, alpha=0.8, lw=0)
    if threshold is not None:
        ax.axhline(threshold, color=PALETTE[1], lw=1, ls="--", label="flood threshold")
    if target is not None:
        ax.axhline(target, color=PALETTE[2], lw=1, ls=":", label="ISA-18.2 target")
    ax.set_ylabel(f"alarms / {freq}")
    _dateaxis(ax)
    return _clean(ax)


def plot_hdap(log: AlarmLog, freq="1h", top: int = 20, ax=None):
    """High-density alarm plot: activations of the top alarms per time bin (Kondaveeti et al. 2012)."""
    from .kpi import annunciated

    a = annunciated(log)
    top_alarms = a.to_frame()["alarm"].value_counts().head(top).index.tolist()
    C = a.counts(freq, by="alarm", start=log.start_time.floor(freq), end=log.end_time)
    C = C.reindex(columns=top_alarms, fill_value=0).T
    ax = _ax(ax, (10, 0.25 * len(top_alarms) + 1.5))
    M = C.to_numpy().astype(float)
    M[M == 0] = np.nan
    im = ax.imshow(M, aspect="auto", cmap=SEQ, norm=LogNorm(vmin=1, vmax=max(np.nanmax(M), 2)) if np.isfinite(np.nanmax(M)) else None,
                   interpolation="nearest")
    ax.set_yticks(range(len(top_alarms)), top_alarms, fontsize=7)
    n = C.shape[1]
    ticks = np.linspace(0, n - 1, min(6, n)).astype(int)
    ax.set_xticks(ticks, [C.columns[i].strftime("%b %d") for i in ticks], fontsize=7)
    plt.colorbar(im, ax=ax, label=f"activations / {freq}", fraction=0.025)
    return ax


def plot_pareto(log: AlarmLog, n: int = 10, ax=None, normalize: bool = False, title: str | None = None):
    """Top bad actors (bars) and their cumulative share of the load (line)."""
    from .kpi import top_bad_actors

    t = top_bad_actors(log, n)
    ax = _ax(ax, (8, 3.5))
    vals = t["count"] / t["count"].max() if normalize else t["count"]
    ax.bar(range(len(t)), vals, color=BRAND)
    ax.set_xticks(range(len(t)), t["alarm"], rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("normalised count" if normalize else "annunciations")
    ax2 = ax.twinx()
    ax2.plot(range(len(t)), 100 * t["cumulative"], color=PALETTE[1], marker="o", ms=4)
    ax2.set_ylim(0, 100)
    ax2.set_ylabel("cumulative share (%)", color=PALETTE[1])
    if title:
        ax.set_title(title, fontsize=10)
    _clean(ax)
    ax2.spines["top"].set_visible(False)
    return ax


def plot_eemua(points: dict, ax=None, levels=None):
    """EEMUA 191 performance chart: average vs. peak alarm rate per 10 min.

    ``points`` maps a label to ``(avg_per_10min, peak_per_10min)`` or to an
    :class:`AlarmLog` (computed with :func:`~alarmkit.kpi.load_metrics`).
    """
    from .kpi import EEMUA_LEVELS, load_metrics

    L = EEMUA_LEVELS if levels is None else levels
    ax = _ax(ax, (6, 4.5))
    xs = np.array([0.05, 100])
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.05, 100)
    ax.set_ylim(1, 2000)
    cols = {"predictive": "#009E73", "robust": "#56B4E9", "stable": "#9CC3E6", "reactive": "#E69F00",
            "overloaded": "#D55E00"}
    # disjoint regions, assigned in the order of the table: a cell belongs to the first level it satisfies
    edges_a = sorted({0.05, 100, *[min(v, 100) for v in L["max_avg"]]})
    edges_p = sorted({1.0, 2000, *[min(v, 2000) for v in L["max_peak"]]})
    cells = {}
    for i in range(len(edges_a) - 1):
        for j in range(len(edges_p) - 1):
            ca, cp = np.sqrt(edges_a[i] * edges_a[i + 1]), np.sqrt(edges_p[j] * edges_p[j + 1])
            hit = L[(L["max_avg"] >= ca) & (L["max_peak"] >= cp)]
            lev = hit["level"].iloc[0] if len(hit) else L["level"].iloc[-1]
            ax.fill_between([edges_a[i], edges_a[i + 1]], edges_p[j], edges_p[j + 1],
                            color=cols.get(lev, "#DDDDDD"), alpha=0.35, lw=0)
            cells.setdefault(lev, []).append((edges_a[i], edges_a[i + 1], edges_p[j], edges_p[j + 1]))
    for lev, cs in cells.items():
        a0, a1 = min(c[0] for c in cs), max(c[1] for c in cs)
        p0, p1 = min(c[2] for c in cs), max(c[3] for c in cs)
        ax.text(np.sqrt(a0 * a1), np.sqrt(p0 * p1), lev, ha="center", va="center", fontsize=8, color=INK)
    ax.plot(xs, xs, color=GRAY, lw=0.8, ls=":")  # peak >= average
    for i, (lab, v) in enumerate(points.items()):
        if isinstance(v, AlarmLog):
            m = load_metrics(v)
            v = (m["avg_per_10min"], m["peak_per_10min"])
        ax.scatter(*v, s=60, color=PALETTE[i % len(PALETTE)], edgecolor="white", zorder=3, label=lab)
    ax.set_xlabel("average alarm rate per 10 min")
    ax.set_ylabel("peak alarm rate per 10 min")
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    return _clean(ax)


def plot_priority(logs: dict, ax=None):
    """Priority distribution of annunciated alarms, one bar per log (target 80/15/5 %)."""
    from .kpi import priority_distribution

    ax = _ax(ax, (6, 3))
    dists = {k: priority_distribution(v) for k, v in logs.items()}
    prios = sorted({p for d in dists.values() for p in d.index}, key=str)
    left = np.zeros(len(dists))
    for i, p in enumerate(prios):
        vals = np.array([dists[k].get(p, 0.0) for k in dists]) * 100
        ax.barh(range(len(dists)), vals, left=left, color=PALETTE[i % len(PALETTE)], label=f"priority {p}")
        left += vals
    ax.set_yticks(range(len(dists)), list(dists))
    ax.set_xlabel("share of annunciated alarms (%)")
    ax.legend(fontsize=7, frameon=False, ncol=len(prios), loc="upper center", bbox_to_anchor=(0.5, 1.25))
    return _clean(ax)


def plot_run_lengths(log: AlarmLog, alarm: str, max_run: float = 200, tau: float | None = None, ax=None):
    """Run-length distribution of one alarm and its chatter index."""
    from .kpi import chatter_index, run_lengths

    r = run_lengths(log).get(alarm, np.array([]))
    ax = _ax(ax, (5, 3))
    ax.hist(r[r <= max_run], bins=np.arange(0, max_run + 5, 5), color=BRAND)
    ci = chatter_index(log.filter(alarms=[alarm]), tau=tau)
    psi = float(ci.iloc[0]) if len(ci) else 0.0
    ax.set_title(f"{alarm}: ψ = {psi:.3f} alarms/s", fontsize=9)
    ax.set_xlabel("run length (s)")
    ax.set_ylabel("count")
    return _clean(ax)


def plot_chatter(before: pd.Series, after: pd.Series | None = None, cutoff: float = 0.05, top: int = 20, ax=None,
                 labels=("before", "after")):
    """Chatter indices of the worst alarms (before and after cleaning)."""
    b = before.sort_values(ascending=False).head(top)
    ax = _ax(ax, (8, 3.2))
    x = np.arange(len(b))
    w = 0.4 if after is not None else 0.8
    ax.bar(x - (w / 2 if after is not None else 0), b.to_numpy(), w, color=BRAND, label=labels[0])
    if after is not None:
        ax.bar(x + w / 2, after.reindex(b.index).fillna(0).to_numpy(), w, color=PALETTE[2], label=labels[1])
    ax.axhline(cutoff, color=PALETTE[1], ls="--", lw=1, label="cut-off (3/min)")
    ax.set_xticks(x, b.index, rotation=45, ha="right", fontsize=7)
    ax.set_ylabel("chatter index (1/s)")
    ax.legend(fontsize=7, frameon=False)
    return _clean(ax)


def plot_durations(logs: dict, ax=None, max_s: float = 7200):
    """Distribution of annunciation durations (log scale), one curve per log."""
    ax = _ax(ax, (6, 3))
    bins = np.logspace(0, np.log10(max_s), 40)
    for i, (k, lg) in enumerate(logs.items()):
        d = lg.alarms_only().durations().dropna()
        ax.hist(d.clip(1, max_s), bins=bins, histtype="step", lw=1.5, color=PALETTE[i % len(PALETTE)], label=k,
                density=True)
    ax.set_xscale("log")
    ax.set_xlabel("duration (s)")
    ax.set_ylabel("density")
    ax.legend(fontsize=8, frameon=False)
    return _clean(ax)


def plot_similarity_map(S: pd.DataFrame, order=True, ax=None, max_labels: int = 60):
    """Alarm similarity colour map (ASCM): the similarity matrix with similar alarms side by side."""
    from .correlation import ascm_order

    if order:
        o = ascm_order(S) if order is True else list(order)
        S = S.loc[o, o]
    ax = _ax(ax, (6, 5.4))
    im = ax.imshow(S.to_numpy(), cmap=SEQ, vmin=0, vmax=1, interpolation="nearest")
    if len(S) <= max_labels:
        ax.set_xticks(range(len(S)), S.columns, rotation=90, fontsize=6)
        ax.set_yticks(range(len(S)), S.index, fontsize=6)
    plt.colorbar(im, ax=ax, fraction=0.046, label="similarity")
    return ax


def plot_dendrogram(Z, labels, ax=None, color_threshold=None):
    from scipy.cluster.hierarchy import dendrogram

    ax = _ax(ax, (8, 3.5))
    dendrogram(Z, labels=labels, ax=ax, leaf_rotation=90, leaf_font_size=7, color_threshold=color_threshold,
               above_threshold_color=GRAY)
    return _clean(ax)


def plot_sunburst(log: AlarmLog, hierarchy, levels=("area", "punit", "tag"), ax=None, min_share: float = 0.02):
    """Sunburst (nested pie) of the alarm load over the levels of the plant hierarchy."""
    from .kpi import annunciated

    df = annunciated(log).to_frame()
    for lev in levels:
        df[lev] = [hierarchy.of(t, lev) for t in df["tag"]]
    ax = _ax(ax, (6, 6))
    total = len(df)
    width = 0.8 / len(levels)
    top_vals = sorted(df[levels[0]].unique())
    base_col = {v: PALETTE[i % len(PALETTE)] for i, v in enumerate(top_vals)}
    for li in range(len(levels)):
        grp = df.groupby(list(levels[: li + 1])).size()
        sizes = grp.to_numpy()
        keys = grp.index.tolist()
        cols = []
        for k in keys:
            root = k[0] if isinstance(k, tuple) else k
            c = np.array(plt.matplotlib.colors.to_rgb(base_col[root]))
            cols.append(tuple(c + (1 - c) * 0.25 * li))
        r = 0.2 + width * (li + 1)
        wedges, _ = ax.pie(sizes, radius=r, colors=cols, startangle=90, counterclock=False,
                           wedgeprops=dict(width=width, edgecolor="white", lw=0.6))
        for w_, k, s in zip(wedges, keys, sizes):
            if s / total < min_share:
                continue
            ang = np.deg2rad((w_.theta1 + w_.theta2) / 2)
            rr = r - width / 2
            name = k[-1] if isinstance(k, tuple) else k
            ax.text(rr * np.cos(ang), rr * np.sin(ang), str(name), ha="center", va="center", fontsize=6, color=INK)
    ax.set(aspect="equal")
    return ax


def plot_network(G, ax=None, node_size_by: str | None = "count", edge_width_by: str = "weight",
                 node_color=None, layout: str = "spring", labels: bool = True, seed: int = 0, top_edges: int | None = None,
                 isolated: bool = False, pos=None):
    """Directed network (propagation network, process map) with weighted edges."""
    if hasattr(G, "graph_"):
        G = G.graph_
    ax = _ax(ax, (7, 6))
    H = G.copy()
    H.remove_edges_from(nx.selfloop_edges(H))
    if not isolated:
        H.remove_nodes_from([n for n in list(H) if H.degree(n) == 0])
    if top_edges is not None and H.number_of_edges() > top_edges:
        keep = sorted(H.edges(data=True), key=lambda e: -e[2].get(edge_width_by, 1))[:top_edges]
        H = nx.DiGraph()
        H.add_nodes_from(G.nodes(data=True))
        H.add_edges_from([(a, b, d) for a, b, d in keep])
        H.remove_nodes_from([n for n in list(H) if H.degree(n) == 0])
    if pos is None:
        pos = nx.kamada_kawai_layout(H) if layout == "kk" and len(H) > 2 else (
            nx.circular_layout(H) if layout == "circular" else nx.spring_layout(H, seed=seed, k=1.2 / np.sqrt(max(len(H), 1))))
    sizes = np.array([H.nodes[n].get(node_size_by, 1) if node_size_by else 1 for n in H], dtype=float)
    sizes = 120 + 900 * (sizes / sizes.max()) if sizes.max() > 0 else np.full(len(H), 200.0)
    if node_color is None:
        node_color = [PALETTE[1] if H.nodes[n].get("kind") == "action" else BRAND for n in H]
    w = np.array([d.get(edge_width_by, 1.0) for _, _, d in H.edges(data=True)], dtype=float)
    w = 0.5 + 4 * w / w.max() if len(w) and w.max() > 0 else w
    nx.draw_networkx_nodes(H, pos, ax=ax, node_size=sizes, node_color=node_color, alpha=0.9)
    nx.draw_networkx_edges(H, pos, ax=ax, width=w, edge_color=GRAY, arrows=True, arrowsize=12,
                           connectionstyle="arc3,rad=0.08", node_size=sizes)
    if labels:
        nx.draw_networkx_labels(H, pos, ax=ax, font_size=7, font_color=INK)
    ax.axis("off")
    return ax


def plot_parallel_sequences(patterns: pd.DataFrame, level_map=None, ax=None, max_k: int = 4, top: int = 60,
                            categories=None):
    """Parallel coordinates of frequent sequences (thesis Fig. 5.10).

    Every pattern is a polyline: the x axis is the position in the sequence,
    the y axis the node (state or production unit), the colour the first node
    and the width the support.
    """
    p = patterns[patterns["k"] >= 1].sort_values("support", ascending=False).head(top)
    f = level_map or (lambda s: s)
    seqs = [[f(s) for s in st] for st in p["states"]]
    cats = categories or sorted({s for q in seqs for s in q}, key=str)
    yi = {c: i for i, c in enumerate(cats)}
    starts = sorted({q[0] for q in seqs}, key=str)
    col = {s: PALETTE[i % len(PALETTE)] for i, s in enumerate(starts)}
    ax = _ax(ax, (8, 0.3 * len(cats) + 2))
    smax = p["support"].max() if len(p) else 1
    for q, s in zip(seqs, p["support"]):
        q = q[: max_k + 1]
        ax.plot(range(len(q)), [yi[c] for c in q], color=col[q[0]], lw=0.5 + 4 * s / smax, alpha=0.6)
    ax.set_yticks(range(len(cats)), cats, fontsize=7)
    ax.set_xticks(range(max_k + 1), [f"event {i + 1}" for i in range(max_k + 1)])
    for x in range(max_k + 1):
        ax.axvline(x, color="#DDDDDD", lw=0.8, zorder=0)
    return _clean(ax)


def plot_heatmap(M: pd.DataFrame, ax=None, cmap=None, vmin=None, vmax=None, annotate: bool = False, fmt: str = "{:.2f}",
                 label: str = "", diverging: bool = False):
    ax = _ax(ax, (5.5, 4.5))
    if diverging:
        lim = np.nanmax(np.abs(M.to_numpy())) or 1
        vmin, vmax = -lim, lim
    im = ax.imshow(M.to_numpy(dtype=float), cmap=cmap or (DIV if diverging else SEQ), vmin=vmin, vmax=vmax,
                   interpolation="nearest")
    ax.set_xticks(range(M.shape[1]), [str(c) for c in M.columns], rotation=90, fontsize=7)
    ax.set_yticks(range(M.shape[0]), [str(i) for i in M.index], fontsize=7)
    if annotate:
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                v = M.iat[i, j]
                if pd.notna(v) and v != 0:
                    ax.text(j, i, fmt.format(v), ha="center", va="center", fontsize=6,
                            color="white" if abs(v) > 0.6 * (vmax or np.nanmax(np.abs(M.to_numpy()))) else INK)
    plt.colorbar(im, ax=ax, fraction=0.046, label=label)
    return ax


def plot_far_mar(table: pd.DataFrame, chosen: float | None = None, axes=None):
    """FAR and MAR against the limit (left) and the ROC curve (right)."""
    if axes is None:
        _, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    a, b = axes
    a.plot(table["limit"], table["far"], color=PALETTE[1], label="FAR")
    a.plot(table["limit"], table["mar"], color=PALETTE[0], label="MAR")
    if chosen is not None:
        a.axvline(chosen, color=GRAY, ls="--", lw=1)
    a.set_xlabel("alarm limit")
    a.set_ylabel("rate")
    a.legend(frameon=False, fontsize=8)
    b.plot(table["far"], 1 - table["mar"], color=BRAND)
    b.plot([0, 1], [0, 1], color=GRAY, ls=":", lw=0.8)
    if chosen is not None:
        i = int(np.argmin(np.abs(table["limit"] - chosen)))
        b.scatter(table["far"].iloc[i], 1 - table["mar"].iloc[i], color=PALETTE[1], zorder=3)
    b.set_xlabel("false alarm rate")
    b.set_ylabel("1 − missed alarm rate")
    _clean(a)
    _clean(b)
    return axes


def plot_limits(x: pd.Series, limits: dict, labels: pd.Series | None = None, ax=None, normal_label=0, title=None):
    """A process variable with its alarm limits; abnormal periods shaded."""
    ax = _ax(ax, (9, 2.8))
    ax.plot(x.index, x.to_numpy(), color=BRAND, lw=0.7)
    for k, v in limits.items():
        ax.axhline(v, color=PALETTE[1] if k.upper().startswith("H") else PALETTE[2], ls="--", lw=1, label=f"{k} {v:.2f}")
    if labels is not None:
        lab = labels.reindex(x.index).fillna(normal_label).to_numpy()
        ab = lab != normal_label
        d = np.diff(np.r_[0, ab.astype(int), 0])
        for s, e in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
            ax.axvspan(x.index[s], x.index[min(e, len(x) - 1)], color=PALETTE[3], alpha=0.2, lw=0)
    ax.set_ylabel(x.name or "")
    if title:
        ax.set_title(title, fontsize=9)
    ax.legend(fontsize=7, frameon=False, loc="upper right")
    _dateaxis(ax)
    return _clean(ax)


def plot_alignment(a, b, pairs, ax=None, names=("flood A", "flood B")):
    """Two alarm sequences with the matched positions of their alignment connected."""
    ax = _ax(ax, (max(6, 0.5 * max(len(a), len(b))), 2.2))
    for i, s in enumerate(a):
        ax.text(i, 1, s, ha="center", va="center", fontsize=7, rotation=90,
                bbox=dict(boxstyle="round,pad=0.2", fc="#E8EEF5", ec=BRAND, lw=0.6))
    for j, s in enumerate(b):
        ax.text(j, 0, s, ha="center", va="center", fontsize=7, rotation=90,
                bbox=dict(boxstyle="round,pad=0.2", fc="#FBE9DD", ec=PALETTE[1], lw=0.6))
    for i, j in pairs:
        if i is not None and j is not None:
            ax.plot([i, j], [0.78, 0.22], color=PALETTE[2] if a[i] == b[j] else GRAY, lw=1.2)
    ax.set_xlim(-1, max(len(a), len(b)))
    ax.set_ylim(-0.6, 1.6)
    ax.set_yticks([0, 1], [names[1], names[0]])
    ax.set_xticks([])
    for s in ("top", "right", "bottom", "left"):
        ax.spines[s].set_visible(False)
    return ax


def plot_confusion(y_true, y_pred, labels=None, ax=None, normalize: bool = True):
    from sklearn.metrics import confusion_matrix

    labels = labels if labels is not None else sorted(set(y_true) | set(y_pred), key=str)
    y_true = np.array([str(v) for v in y_true])
    y_pred = np.array([str(v) for v in y_pred])
    labels = [str(v) for v in labels]
    C = confusion_matrix(y_true, y_pred, labels=labels).astype(float)
    if normalize:
        C = C / np.maximum(C.sum(1, keepdims=True), 1)
    M = pd.DataFrame(C, index=labels, columns=labels)
    ax = plot_heatmap(M, ax=ax, vmin=0, vmax=1 if normalize else None, annotate=True,
                      fmt="{:.2f}" if normalize else "{:.0f}", label="share" if normalize else "count")
    ax.set_xlabel("predicted")
    ax.set_ylabel("true")
    return ax


def plot_embedding(pca: pd.DataFrame, ax=None, top: int = 12):
    """Alarms on the first two principal components of the LSTM embedding; the most significant labelled."""
    ax = _ax(ax, (6, 5))
    ax.scatter(pca["PC1"], pca["PC2"], s=18, color=BRAND, alpha=0.7)
    for name, r in pca.head(top).iterrows():
        ax.annotate(str(name), (r["PC1"], r["PC2"]), fontsize=7, color=PALETTE[1], xytext=(3, 3),
                    textcoords="offset points")
    ax.axhline(0, color="#DDDDDD", lw=0.8)
    ax.axvline(0, color="#DDDDDD", lw=0.8)
    ax.set_xlabel("PC1")
    ax.set_ylabel("PC2")
    return _clean(ax)


def plot_suppression(report: pd.DataFrame, ax=None):
    """Share of the annunciations of each alarm that the rules predicted (thesis Fig. 4.12)."""
    r = report.sort_values("ratio", ascending=True)
    ax = _ax(ax, (7, 0.32 * len(r) + 1.2))
    y = np.arange(len(r))
    ax.barh(y, r["ratio"], color=PALETTE[2], label="suppressible")
    ax.barh(y, 1 - r["ratio"], left=r["ratio"], color="#C9D3DD", label="shown")
    for i, t in enumerate(r["total"]):
        ax.text(1.01, i, f"{int(t)}", va="center", fontsize=7, color=GRAY)
    ax.set_yticks(y, r.index, fontsize=7)
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of the annunciations (number of annunciations on the right)")
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    return _clean(ax)


def plot_fault_complexity(df: pd.DataFrame, ax=None):
    """Faults by the number and the maximal length of their characteristic sequences (thesis Fig. 4.9)."""
    ax = _ax(ax, (5, 4))
    d = df[df["n_sequences"] > 0]
    ax.scatter(d["n_sequences"], d["max_length"], s=60, color=BRAND)
    for _, r in d.iterrows():
        ax.annotate(str(r["fault"]), (r["n_sequences"], r["max_length"]), fontsize=8, xytext=(4, 2),
                    textcoords="offset points")
    ax.set_xscale("log")
    ax.set_xlabel("number of characteristic sequences")
    ax.set_ylabel("maximal sequence length (k)")
    return _clean(ax)


def plot_drift(values: pd.Series, flags: pd.Series, ax=None, title: str | None = None):
    ax = _ax(ax, (8, 2.8))
    ax.plot(values.index, values.to_numpy(), color=BRAND, marker="o", ms=3, lw=1)
    hit = flags[flags].index
    if len(hit):
        ax.scatter(hit, values.loc[hit], color=PALETTE[1], s=50, zorder=3, label="drift detected")
        ax.legend(fontsize=7, frameon=False)
    if title:
        ax.set_title(title, fontsize=9)
    _dateaxis(ax)
    return _clean(ax)


def plot_risk(risk: pd.Series, alarm_times, threshold: float = 0.5, ax=None):
    """Predicted risk of an alarm over time with the actual activations."""
    ax = _ax(ax, (9, 2.6))
    ax.plot(risk.index, risk.to_numpy(), color=BRAND, lw=0.8)
    ax.axhline(threshold, color=GRAY, ls=":", lw=1)
    for t in alarm_times:
        ax.axvline(t, color=PALETTE[1], lw=0.8, alpha=0.7)
    ax.set_ylim(0, 1)
    ax.set_ylabel("risk")
    _dateaxis(ax)
    return _clean(ax)


def plot_accuracy_curve(curves: dict, x: str = "seconds", ax=None):
    """Accuracy of early classification against the observed time (or number of alarms)."""
    ax = _ax(ax, (6, 3.2))
    for i, (k, df) in enumerate(curves.items()):
        ax.plot(df[x], df["accuracy"], marker="o", ms=3, color=PALETTE[i % len(PALETTE)], label=k)
    ax.set_xlabel("observed seconds" if x == "seconds" else "observed alarms")
    ax.set_ylabel("accuracy")
    ax.set_ylim(0, 1.02)
    ax.legend(fontsize=8, frameon=False)
    return _clean(ax)


def plot_process(edges: pd.DataFrame, ax=None, top_edges: int = 30, alarm_to_action: bool = True):
    """Map of which alarms (left) are answered by which operator actions (right)."""
    e = edges
    if alarm_to_action:
        e = e[(e["source_kind"].isin(["alarm", "warning"])) & (e["target_kind"] == "action")]
    e = e.sort_values("count", ascending=False).head(top_edges)
    left = list(e.groupby("source")["count"].sum().sort_values(ascending=False).index)
    right = list(e.groupby("target")["count"].sum().sort_values(ascending=False).index)
    ax = _ax(ax, (7, 0.28 * max(len(left), len(right)) + 1.5))
    yl = {a: i for i, a in enumerate(left)}
    yr = {a: i * (len(left) - 1) / max(len(right) - 1, 1) for i, a in enumerate(right)}
    wmax = e["count"].max() if len(e) else 1
    for r in e.itertuples():
        ax.plot([0, 1], [yl[r.source], yr[r.target]], color=GRAY, lw=0.4 + 4 * r.count / wmax, alpha=0.6)
    ax.scatter([0] * len(left), [yl[a] for a in left], s=40, color=BRAND, zorder=3)
    ax.scatter([1] * len(right), [yr[a] for a in right], s=40, color=PALETTE[1], zorder=3)
    for a in left:
        ax.text(-0.03, yl[a], a, ha="right", va="center", fontsize=7)
    for a in right:
        ax.text(1.03, yr[a], a, ha="left", va="center", fontsize=7)
    ax.text(0, -1.2, "alarms", ha="center", fontsize=8, color=BRAND)
    ax.text(1, -1.2, "operator actions", ha="center", fontsize=8, color=PALETTE[1])
    ax.set_xlim(-0.35, 1.35)
    ax.invert_yaxis()
    ax.axis("off")
    return ax


def plot_alarm_tree(model, ax=None, class_names: dict | None = None, max_depth: int = 4):
    """The alarm-design tree of :class:`~alarmkit.design.AlarmLimitTree`: alarm limits at the splits, faults at the leaves.

    Connectors are drawn with horizontal and vertical segments only.
    """
    t = model.tree_.tree_
    names = list(model.feature_names_in_)
    pos, leaves = {}, [0]

    def place(node, depth):
        L, R = t.children_left[node], t.children_right[node]
        if L == R or depth == max_depth:
            pos[node] = (leaves[0], depth)
            leaves[0] += 1
            return
        place(L, depth + 1)
        place(R, depth + 1)
        pos[node] = ((pos[L][0] + pos[R][0]) / 2, depth)

    place(0, 0)
    ax = _ax(ax, (max(7, 1.05 * leaves[0]), 1.25 * (max_depth + 1)))
    lim = model.alarm_limits_.set_index("node") if len(model.alarm_limits_) else None
    for node, (x, d) in pos.items():
        L, R = t.children_left[node], t.children_right[node]
        internal = L != R and d < max_depth
        if internal:
            r = lim.loc[node] if lim is not None and node in lim.index else None
            txt = f"{names[t.feature[node]]}\n≤ {t.threshold[node]:.2f}"
            if r is not None:
                txt += f"\n[{r['variable']}.{r['condition']}]"
            ax.text(x, -d, txt, ha="center", va="center", fontsize=9, color=INK,
                    bbox=dict(boxstyle="round,pad=0.3", fc="#E8EEF5", ec=BRAND, lw=0.6))
            for child, lab in ((L, "yes"), (R, "no")):
                cx, cd = pos[child]
                ax.plot([x, x], [-d - 0.22, -d - 0.5], color=GRAY, lw=0.8)
                ax.plot([x, cx], [-d - 0.5, -d - 0.5], color=GRAY, lw=0.8)
                ax.plot([cx, cx], [-d - 0.5, -cd + 0.22], color=GRAY, lw=0.8)
                ax.text(cx, -d - 0.62, lab, ha="center", va="center", fontsize=7.5, color=GRAY)
        else:
            v = t.value[node][0]
            c = model.classes_[int(np.argmax(v))]
            label = (class_names or {}).get(c, c)
            more = "" if L == R else "\n…"
            ax.text(x, -d, f"{label}{more}", ha="center", va="center", fontsize=9,
                    color="white", bbox=dict(boxstyle="round,pad=0.3", fc=PALETTE[2] if str(c) == str(model.normal_label)
                                             else PALETTE[1], ec="none"))
    ax.set_xlim(-0.8, leaves[0] - 0.2)
    ax.set_ylim(-max_depth - 0.6, 0.6)
    ax.axis("off")
    return ax


def plot_kpi_dashboard(log: AlarmLog, title: str = "", by: str | None = None):
    """Four-panel overview: alarm rate, bad actors, EEMUA chart and durations."""
    fig = plt.figure(figsize=(11, 7))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.1])
    plot_alarm_rate(log, ax=fig.add_subplot(gs[0, :]), by=by)
    plot_pareto(log, ax=fig.add_subplot(gs[1, 0]))
    plot_eemua({"this log": log}, ax=fig.add_subplot(gs[1, 1]))
    if title:
        fig.suptitle(title, fontsize=11)
    fig.tight_layout()
    return fig


def plot_event_tree(tree: pd.DataFrame, prefix=None, ax=None):
    """Event tree of :func:`~alarmkit.prediction.event_tree`: probable continuations of a sequence.

    Time runs to the right; every node is a predicted event with its transition
    probability, and the path probability is printed after each leaf.
    Connectors use horizontal and vertical segments only.
    """
    t = tree.copy()
    children = {}
    for r in t.itertuples():
        children.setdefault(r.parent, []).append(r.path)
    ypos, counter = {}, [0]

    def place(path):
        ch = children.get(path, [])
        if not ch:
            ypos[path] = counter[0]
            counter[0] += 1
        else:
            for c in ch:
                place(c)
            ypos[path] = float(np.mean([ypos[c] for c in ch]))

    place(())
    depth = int(t["depth"].max()) if len(t) else 0
    ax = _ax(ax, (1.75 * (depth + 1) + 0.6, max(2.0, 0.36 * counter[0] + 0.5)))
    root = " > ".join(map(str, prefix)) if prefix is not None else "observed"
    ax.text(0, -ypos[()], root, ha="center", va="center", fontsize=8, color="white",
            bbox=dict(boxstyle="round,pad=0.3", fc=BRAND, ec="none"))
    info = {r.path: r for r in t.itertuples()}
    for path, r in info.items():
        x, y = len(path), -ypos[path]
        px, py = len(r.parent), -ypos[r.parent]
        xm = px + 0.5
        ax.plot([px + 0.42, xm], [py, py], color=GRAY, lw=0.8)
        ax.plot([xm, xm], [py, y], color=GRAY, lw=0.8)
        ax.plot([xm, x - 0.42], [y, y], color=GRAY, lw=0.4 + 2.6 * r.probability, solid_capstyle="butt")
        ax.text(x, y, f"{r.event}\n{r.probability:.2f}", ha="center", va="center", fontsize=8, color=INK,
                bbox=dict(boxstyle="round,pad=0.25", fc="#E8EEF5", ec=BRAND, lw=0.6))
        if r.leaf:
            ax.text(x + 0.47, y, f"{r.path_probability:.2f}", ha="left", va="center", fontsize=8, color=PALETTE[1])
    ax.set_xlim(-0.6, depth + 0.9)
    ax.set_ylim(-counter[0] + 0.4, 0.6)
    ax.axis("off")
    return ax


def plot_display_matrix(G, display_of, ax=None, title: str | None = None):
    """Transition counts between events, ordered and framed by display.

    A good set of displays gives a block-diagonal picture: the transitions
    stay inside the frames.
    """
    f = display_of if callable(display_of) else lambda e: display_of.get(e, "?")
    nodes = sorted(G, key=lambda n: (str(f(n)), str(n)))
    idx = {n: i for i, n in enumerate(nodes)}
    M = np.zeros((len(nodes), len(nodes)))
    for a, b, w in G.edges(data="count", default=1.0):
        M[idx[a], idx[b]] = w
    ax = _ax(ax, (5, 5))
    ax.imshow(np.log10(M + 1), cmap=SEQ, interpolation="nearest")
    start = 0
    disp = [str(f(n)) for n in nodes]
    ticks, labels = [], []
    for i in range(1, len(nodes) + 1):
        if i == len(nodes) or disp[i] != disp[start]:
            ax.add_patch(plt.Rectangle((start - 0.5, start - 0.5), i - start, i - start, fill=False, ec=PALETTE[1], lw=1.2))
            ticks.append((start + i - 1) / 2)
            labels.append(disp[start])
            start = i
    ax.set_xticks([])
    ax.set_yticks(ticks, labels, fontsize=7)
    ax.set_xlabel("following event")
    if title:
        ax.set_title(title, fontsize=9)
    return ax
