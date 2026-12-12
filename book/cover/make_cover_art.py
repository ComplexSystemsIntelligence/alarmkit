"""Generate the cover artwork of the book from a real alarmkit run.

Four weeks of the benchmark plant are drawn as an "alarm barcode": every row
is one of the most frequent alarm states (ordered by plant area), every tick
one annunciation, coloured by the area of the plant. The faults show up as
vertical bands where many rows light up together, the chattering compressor
alarm as dense stripes. Output: ``cover_art.png`` (transparent background).

Usage: python book/cover/make_cover_art.py
"""

from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import alarmkit as ak  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
COLORS = {"A100": "#56B4E9", "A200": "#F07B3F", "A300": "#2BC08E"}


def main(out=HERE / "cover_art.png", W=21.0, H=19.0):
    res = ak.datasets.load_plant(days=28, state_based=True)
    df = res.log.alarms_only().to_frame()
    df["area"] = [res.hierarchy.of(t, "area") for t in df["tag"]]
    top = df["alarm"].value_counts().head(56).index
    df = df[df["alarm"].isin(top)]
    order = (df.groupby("alarm")["area"].first().reset_index().sort_values(["area", "alarm"])["alarm"].tolist())
    row = {a: i for i, a in enumerate(order)}
    t0 = df["start"].min()
    x = (df["start"] - t0).dt.total_seconds().to_numpy() / 86400.0
    y = df["alarm"].map(row).to_numpy()
    c = df["area"].map(COLORS).to_numpy()
    fig = plt.figure(figsize=(W / 2.54, H / 2.54), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor("none")
    fig.patch.set_alpha(0.0)
    d = (df["end"] - df["start"]).dt.total_seconds().fillna(60).clip(2400, 8 * 3600).to_numpy() / 86400.0
    ax.barh(y, d, left=x, height=0.78, color=c, alpha=0.9, lw=0)
    ax.set_xlim(0, 28)
    ax.set_ylim(len(order) - 0.5, -0.5)
    ax.axis("off")
    fig.savefig(out, transparent=True)
    print("wrote", out, len(df), "annunciations of", len(order), "alarms")


if __name__ == "__main__":
    main()
