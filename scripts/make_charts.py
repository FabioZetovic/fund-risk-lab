"""Draw the README charts into docs/charts/*.png.

Run with:  uv run python scripts/make_charts.py
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files, no window

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fund_risk_lab.analysis import eligible, fund_table, vev_by_fund, window_stats
from fund_risk_lab.data import (
    PROJECT_ROOT,
    REFERENCE_SNAPSHOT,
    apply_exclusions,
    build_funds,
    build_prices,
    latest_snapshot,
    load_exclusions,
    load_raw,
)
from fund_risk_lab.metrics import MRM_UPPER_BOUNDS

OUT_DIR = PROJECT_ROOT / "docs" / "charts"

# Colours (validated: blue/orange pass colour-blind checks; blues form an ordinal ramp)
SURFACE = "#fcfcfb"
TEXT = "#0b0b0b"
TEXT_2 = "#52514e"
GRID = "#e4e3df"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
SRI_BLUES = {1: "#86b6ef", 2: "#2a78d6", 3: "#104281"}

plt.rcParams.update(
    {
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "font.size": 10,
        "axes.edgecolor": GRID,
        "axes.labelcolor": TEXT_2,
        "xtick.color": TEXT_2,
        "ytick.color": TEXT_2,
        "text.color": TEXT,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)

# Short names for the seven funds whose KID class differs from measured volatility
SHORT = {
    "ZB Adaptive Balanced": "1 ZB Adaptive Balanced",
    "ZB World Brands Select": "2 ZB World Brands Select",
    "Erste MULTI ASSET": "3 Erste Multi Asset",
    "Eurizon HR Equity World fond": "4 Eurizon HR Equity World",
    "Eurizon Manager Selection Fund - MS 20": "5 Eurizon MS 20",
    "Eurizon Fund - Flexible Equity Strategy": "6 Eurizon Flexible Equity",
    "Eurizon Fund - Equity China A": "7 Eurizon Equity China A",
}


def band_lines(ax, horizontal: bool, upto: float) -> None:
    """Draw the MRM class boundaries (5%, 12%, 20%, ...) and label the classes."""
    bounds = [b * 100 for b in MRM_UPPER_BOUNDS if b * 100 <= upto]
    for b in bounds:
        if horizontal:
            ax.axhline(b, color=TEXT_2, lw=0.8, ls=(0, (4, 3)), zorder=1)
        else:
            ax.axvline(b, color=TEXT_2, lw=0.8, ls=(0, (4, 3)), zorder=1)


def chart_sri_vs_volatility(analysed: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8, 5.2))
    rng = np.random.default_rng(0)  # fixed seed: same jitter every run
    match = analysed[analysed["class_gap"] == 0]
    differ = analysed[analysed["class_gap"] != 0]

    for subset, colour, label, size in [
        (match, BLUE, f"Measured class = KID SRI ({len(match)})", 36),
        (differ, ORANGE, f"Differs by one class ({len(differ)})", 64),
    ]:
        x = subset["risk"] + rng.uniform(-0.18, 0.18, len(subset))
        ax.scatter(x, subset["volatility"] * 100, s=size, color=colour, label=label,
                   edgecolor=SURFACE, linewidth=1.5, zorder=3)

    # number the seven differing funds so they can be found in the findings
    # funds 3 and 5 sit almost on top of each other, so their labels go on opposite sides
    left_side = {"3"}
    for row in differ.itertuples():
        number = SHORT[row.name].split()[0]
        dx, ha = (-0.24, "right") if number in left_side else (0.24, "left")
        ax.annotate(number, (row.risk + dx, row.volatility * 100), color=TEXT,
                    fontsize=9, va="center", ha=ha, zorder=4)

    ax.set_yscale("log")
    ax.set_ylim(0.03, 40)
    ax.set_yticks([0.1, 0.5, 1, 5, 12, 20, 30])
    ax.set_yticklabels(["0.1%", "0.5%", "1%", "5%", "12%", "20%", "30%"])
    band_lines(ax, horizontal=True, upto=30)
    for cls, (lo, hi) in {1: (0.03, 0.5), 2: (0.5, 5), 3: (5, 12), 4: (12, 20), 5: (20, 30)}.items():
        ax.text(5.62, np.sqrt(lo * hi), f"class {cls}", color=TEXT_2, fontsize=8, va="center")
    ax.set_xlim(0.5, 6.1)
    ax.set_xticks([1, 2, 3, 4, 5])
    ax.set_xlabel("KID risk class (SRI)")
    ax.set_ylabel("Measured volatility (annualised, weekly returns, log scale)")
    ax.set_title("KID risk class vs measured volatility, 73 open funds", loc="left",
                 fontsize=12, color=TEXT)
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "sri_vs_volatility.png", dpi=150)
    plt.close(fig)


def chart_mismatches(differ: pd.DataFrame) -> None:
    d = differ.sort_values("volatility").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8, 4.8))
    y = np.arange(len(d))
    for i, row in d.iterrows():
        ax.plot([row.volatility * 100, row.vev * 100], [i, i], color=GRID, lw=2, zorder=2)
    # weekly = open ring, VEV = filled dot, so both stay visible when they coincide
    ax.scatter(d["volatility"] * 100, y, s=150, facecolor="none", edgecolor=BLUE, linewidth=2,
               label="Weekly volatility (our measure)", zorder=4)
    ax.scatter(d["vev"] * 100, y, s=56, color=ORANGE, edgecolor=SURFACE, linewidth=1.2,
               label="VEV (regulation's formula, daily prices)", zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{SHORT[n]}  (KID {r})" for n, r in zip(d["name"], d["risk"])])
    band_lines(ax, horizontal=False, upto=22)
    for b in [5, 12, 20]:
        ax.text(b, len(d) - 0.35, f"{b}%", color=TEXT_2, fontsize=8, ha="center")
    ax.set_xlim(2, 22)
    ax.set_xlabel("Annualised volatility (%)")
    ax.set_title("Seven differing funds: our measure vs the regulation's VEV",
                 loc="left", fontsize=12, color=TEXT)
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.set_ylim(-0.7, len(d) - 0.1)
    # legend in one row below the chart, outside the data area
    fig.legend(*ax.get_legend_handles_labels(), frameon=False, loc="lower center", ncol=2,
               handletextpad=0.4, columnspacing=2.0)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT_DIR / "mismatches_weekly_vs_vev.png", dpi=150)
    plt.close(fig)


def chart_bonds_2022(bonds: pd.DataFrame) -> None:
    b = bonds.sort_values("window_return", ascending=False).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8, 6))
    colours = b["risk"].map(SRI_BLUES)
    ax.barh(np.arange(len(b)), b["window_return"] * 100, color=colours, height=0.72,
            edgecolor=SURFACE, linewidth=1, zorder=3)
    ax.set_yticks(np.arange(len(b)))
    ax.set_yticklabels(b["name"].str.replace(" · Retailtranche: EUR R01", "", regex=False),
                       fontsize=8)
    for i, value in enumerate(b["window_return"] * 100):
        ax.text(value - 0.3, i, f"{value:.1f}%", va="center", ha="right", fontsize=7.5, color=TEXT_2)
    ax.axvline(0, color=TEXT_2, lw=0.8)
    ax.set_xlim(-24, 2)
    ax.set_xlabel("Return in 2022 (%)")
    ax.set_title("Bond funds in 2022, coloured by KID risk class", loc="left", fontsize=12,
                 color=TEXT)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in SRI_BLUES.values()]
    counts = b["risk"].value_counts()
    ax.legend(handles, [f"SRI {k} ({counts.get(k, 0)})" for k in SRI_BLUES], frameon=False,
              loc="upper left")
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(OUT_DIR / "bonds_2022.png", dpi=150)
    plt.close(fig)


def snapshot_from_args() -> Path:
    """--snapshot PATH picks a snapshot; without it, the newest one in data/raw is used."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--snapshot",
        type=Path,
        default=None,
        help=f"snapshot JSON to use (README numbers: {REFERENCE_SNAPSHOT.relative_to(PROJECT_ROOT)})",
    )
    args = parser.parse_args()
    return args.snapshot if args.snapshot is not None else latest_snapshot()


def main() -> None:
    snapshot = snapshot_from_args()
    raw = load_raw(snapshot)
    funds = build_funds(raw)
    prices = apply_exclusions(build_prices(raw), load_exclusions())
    analysed = eligible(fund_table(funds, prices))

    differ = analysed[analysed["class_gap"] != 0]
    vev = vev_by_fund(funds[funds["fund_id"].isin(differ["fund_id"])], prices)
    differ = differ.merge(vev[["fund_id", "vev"]], on="fund_id")

    bonds = analysed[analysed["type"] == "bond"].merge(
        window_stats(prices, "2022-01-01", "2022-12-31"), on="fund_id"
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    chart_sri_vs_volatility(analysed)
    chart_mismatches(differ)
    chart_bonds_2022(bonds)
    print(f"Snapshot: {snapshot.name}")
    print(f"Wrote 3 charts to {OUT_DIR.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
