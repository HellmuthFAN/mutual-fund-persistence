"""Draw every chart and GIF in assets/ from the published workbooks.

Two figures also need NAV history from mfapi.in; it is cached after the first run.
"""
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image

from common import (HORIZONS, QUARTILES, ROOT, YEARLY, counts, fund_returns, matched_funds,
                    percent, ranking, rerank)
from fetch_nav import block_returns, daily_nav, fetch_scheme, month_start_nav

ASSETS = ROOT / "assets"
INK, MUTED, GRID, PALE = "#191919", "#666666", "#e7e7e7", "#c9c9c9"
BLUE, ORANGE = "#257de0", "#f47230"
ORDINAL = ["#84b9f3", "#519ced", "#2370cd", "#0e3d7e"]
HEAT = LinearSegmentedColormap.from_list("blue", ["#f4f9ff", "#cce3fd", "#84b9f3", "#338ced", "#1757ac"])
HEAT_MAX = 60

plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11, "text.color": INK,
    "axes.edgecolor": PALE, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "figure.facecolor": "white", "savefig.facecolor": "white",
})


def titles(fig, title, subtitle, x=0.04, top=0.965, gap=0.06):
    fig.text(x, top, title, fontsize=15, fontweight="bold", va="top")
    fig.text(x, top - gap, subtitle, fontsize=10.5, color=MUTED, va="top")


def save(fig, name):
    fig.savefig(ASSETS / name, dpi=150)
    plt.close(fig)
    print("wrote", name)


def frame_of(fig, dpi=100):
    buffer = io.BytesIO()
    fig.savefig(buffer, dpi=dpi)
    plt.close(fig)
    return Image.open(buffer).convert("RGB")


def save_gif(frames, durations, name):
    """Write a looping GIF with one palette shared by all frames, so colours do not flicker."""
    sample = Image.new("RGB", (frames[0].width, frames[0].height * 3))
    for slot, index in enumerate((0, len(frames) // 2, len(frames) - 1)):
        sample.paste(frames[index], (0, slot * frames[0].height))
    palette = sample.quantize(128)
    colours = palette.getpalette()
    lightest = max(range(0, len(colours), 3), key=lambda i: sum(colours[i:i + 3]))
    colours[lightest:lightest + 3] = [255, 255, 255]
    palette.putpalette(colours)
    indexed = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    indexed[0].save(ASSETS / name, save_all=True, append_images=indexed[1:],
                    duration=durations, loop=0, optimize=True)
    print("wrote", name, len(frames), "frames", round((ASSETS / name).stat().st_size / 1e6, 2), "MB")


def heatmap(ax, table, label_rows=True, numbers=True):
    for r in range(4):
        for c in range(4):
            value = table.iloc[r, c]
            ax.add_patch(Rectangle((c + .02, r + .02), .96, .96, lw=0,
                                   color=HEAT(min(value / HEAT_MAX, 1))))
            if numbers:
                ax.text(c + .5, r + .5, f"{value:.1f}%", ha="center", va="center", fontsize=12,
                        color="white" if value > 45 else INK, fontweight="bold" if r == c else "normal")
    ax.set(xlim=(0, 4), ylim=(4, 0), aspect="equal")
    ax.set_xticks(np.arange(4) + .5, QUARTILES)
    ax.set_yticks(np.arange(4) + .5, QUARTILES if label_rows else [""] * 4)
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)


def matrices():
    fig, axes = plt.subplots(1, 3, figsize=(12, 5.4))
    fig.subplots_adjust(left=.07, right=.98, top=.76, bottom=.1, wspace=.1)
    titles(fig, "Where funds went next, by starting quartile (published results)",
           "Each row sums to 100%. Pure chance would put about 25% in every cell. Bold = stayed in the same quartile.")
    for ax, years in zip(axes, HORIZONS):
        frame = ranking(years)
        heatmap(ax, percent(counts(frame)), label_rows=years == 1)
        ax.set_title(f"{years}-year blocks  ·  {len(frame):,} fund moves", fontsize=11.5, loc="left", pad=8)
        ax.set_xlabel("Quartile in the next block")
    axes[0].set_ylabel("Quartile in the first block")
    save(fig, "transition-matrices.png")


def yearly_matrices():
    """Yearly 1-year matrices, read from the yearly workbook: {year: (n transitions, % table)}."""
    rows = list(openpyxl.load_workbook(YEARLY, read_only=True)["1Y_Yearly_Aggregates"].values)
    found = {}
    for i, row in enumerate(rows):
        if row[0] and "Ending in Year" in str(row[0]):
            year = int(str(row[0]).split(":")[1])
            start = next(j for j in range(i, len(rows)) if rows[j][0] == "Q1")
            table = pd.DataFrame([r[1:5] for r in rows[start:start + 4]], index=QUARTILES,
                                 columns=QUARTILES, dtype=float)
            found[year] = (int(str(rows[i + 1][0]).split()[2]), table)
    return found


def matrix_by_year():
    data = yearly_matrices()
    frames, durations = [], []
    years = list(data)
    for position, year in enumerate(years):
        following = data[years[(position + 1) % len(years)]][1]
        for step in range(5):
            mix = step / 5
            fig, ax = plt.subplots(figsize=(6.4, 6.6))
            fig.subplots_adjust(left=.13, right=.95, top=.79, bottom=.15)
            titles(fig, f"1-year quartile moves ending in {year}",
                   f"Published results, {data[year][0]} monthly start dates. Chance is about 25% per cell.", gap=.055)
            # Blended frames are only a colour fade, so they carry no numbers.
            heatmap(ax, data[year][1] * (1 - mix) + following * mix, numbers=step == 0)
            ax.set_xlabel("Quartile in the next year")
            ax.set_ylabel("Quartile in the first year")
            for i, y in enumerate(years):
                fig.text(.13 + i * .083, .035, str(y), fontsize=10, color=INK if y == year else PALE,
                         fontweight="bold" if y == year else "normal")
            frames.append(frame_of(fig, 90))
            durations.append(1800 if step == 0 else 60)
    save_gif(frames, durations, "matrix-by-year.gif")


def smooth(t):
    return t * t * (3 - 2 * t)


def fund_moves():
    matched = matched_funds()
    frame = ranking(3)
    frame = rerank(frame[frame["fund_name"].isin(matched)])
    period = frame["transition_period"].iloc[-1]
    one = frame[frame["transition_period"] == period].reset_index(drop=True)
    first, last = one.iloc[0][["start", "middle"]], one.iloc[0][["start2", "end"]]

    def slots(block):
        order = one.sort_values(f"return_p{block}", ascending=False)
        place = {}
        for q in QUARTILES:
            for i, fund in enumerate(order.index[order[f"quartile_p{block}"] == q]):
                place[fund] = (i, QUARTILES.index(q))
        return place

    a, b = slots(1), slots(2)
    table = counts(one)
    stayed = int(np.trace(table))
    frames, durations = [], []
    steps = [0] * 1 + list(np.linspace(0, 1, 22)) + [1]
    for n, t in enumerate(steps):
        fig, ax = plt.subplots(figsize=(8.6, 5.4))
        fig.subplots_adjust(left=.02, right=.98, top=.8, bottom=.1)
        titles(fig, "What one transition looks like",
               f"{len(one)} funds ranked over {first.iloc[0]} to {first.iloc[1]}, then again over "
               f"{last.iloc[0]} to {last.iloc[1]}. One dot per fund.")
        for x, head in ((0, "First 3 years"), (11.5, "Next 3 years")):
            ax.text(x + 1.6, -.72, head, fontsize=12, fontweight="bold", ha="left")
            for r, q in enumerate(QUARTILES):
                ax.add_patch(FancyBboxPatch((x + 1.55, r - .36), 7.6, .72, lw=0, facecolor="#f5f6f8",
                                            boxstyle="round,pad=0,rounding_size=.12", mutation_aspect=.12))
                ax.text(x + 1.3, r, q, ha="right", va="center", fontsize=12, color=MUTED, zorder=4,
                        bbox={"facecolor": "white", "edgecolor": "none", "pad": 2})
        for fund in one.index:
            (xa, ya), (xb, yb) = a[fund], b[fund]
            lag = .3 * ya / 3
            s = smooth(np.clip((t - lag) / .7, 0, 1))
            start, end = np.array([2.1 + xa * .95, ya]), np.array([13.6 + xb * .95, yb])
            here = start + (end - start) * s
            colour = ORDINAL[3 - ya]
            if 0 < s:
                ax.plot(*zip(start, here), color=colour, lw=1, alpha=.28, zorder=1)
                ax.scatter(*start, s=60, facecolor="none", edgecolor=colour, lw=1, alpha=.5, zorder=2)
            ax.scatter(*here, s=95, color=colour, edgecolor="white", lw=1.2, zorder=3)
        note = (f"{stayed} of {len(one)} stayed in the same quartile" if t == 1
                else "Darker dot = better quartile at the start")
        fig.text(.04, .035, note, fontsize=11, color=INK if t == 1 else MUTED,
                 fontweight="bold" if t == 1 else "normal")
        ax.set(xlim=(0, 21), ylim=(3.5, -1))
        ax.axis("off")
        frames.append(frame_of(fig))
        durations.append(1800 if n == 0 else 3500 if n == len(steps) - 1 else 75)
    save_gif(frames, durations, "fund-moves.gif")


def sliding_blocks():
    code = 100033
    payload = fetch_scheme(code)
    monthly = month_start_nav(daily_nav(payload))["2014-01":"2025-07"]
    x = monthly.index.to_timestamp()
    frames, durations = [], []
    starts = pd.period_range("2014-01", "2019-07", freq="M")[::3]
    for n, start in enumerate(starts):
        mid, end = start + 36, start + 72
        growth = [((monthly[q] / monthly[p]) ** (1 / 3) - 1) * 100 for p, q in ((start, mid), (mid, end))]
        fig, ax = plt.subplots(figsize=(8.6, 4.8))
        fig.subplots_adjust(left=.09, right=.97, top=.82, bottom=.1)
        titles(fig, "Two back-to-back 3-year blocks slide forward in time",
               "NAV of Aditya Birla Sun Life Large & Mid Cap Fund (Regular, Growth), first value of each month", gap=.07)
        ax.plot(x, monthly, color=PALE, lw=1.5)
        ceiling = monthly.max() * 1.3
        for (p, q), colour, value, label in zip(((start, mid), (mid, end)), (BLUE, ORANGE), growth, ("Block 1", "Block 2")):
            part = monthly[p:q]
            ax.axvspan(p.to_timestamp(), q.to_timestamp(), color=colour, alpha=.08, lw=0)
            ax.plot(part.index.to_timestamp(), part, color=colour, lw=2.2)
            ax.scatter([p.to_timestamp(), q.to_timestamp()], [monthly[p], monthly[q]], color=colour, s=36,
                       edgecolor="white", zorder=3)
            centre = p.to_timestamp() + (q.to_timestamp() - p.to_timestamp()) / 2
            ax.text(centre, ceiling * .985, f"{label}: {value:.1f}% a year", ha="center", va="top", fontsize=11.5, fontweight="bold")
            ax.text(centre, ceiling * .91, f"{p} to {q}", ha="center", va="top", fontsize=10, color=MUTED)
        ax.set(ylim=(0, ceiling), xlim=(x[0], x[-1]), ylabel="NAV (₹)")
        ax.tick_params(length=0)
        frames.append(frame_of(fig))
        durations.append(1600 if n in (0, len(starts) - 1) else 260)
    save_gif(frames, durations, "sliding-blocks.gif")


def with_and_without():
    matched = matched_funds()
    panels = [("Q1", "Q1", "Winners that stayed winners\n(Q1 to Q1)"), ("Q4", "Q4", "Losers that stayed losers\n(Q4 to Q4)"),
              ("Q3", "Q1", "Below-median funds that rose to the top\n(Q3 to Q1)")]
    published = {y: percent(counts(ranking(y))) for y in HORIZONS}
    subset = {y: ranking(y).loc[lambda f: f["fund_name"].isin(matched)] for y in HORIZONS}
    checked = {y: percent(counts(rerank(subset[y]))) for y in HORIZONS}
    fig, axes = plt.subplots(1, 3, figsize=(12, 5), sharey=True)
    fig.subplots_adjust(left=.05, right=.98, top=.66, bottom=.09, wspace=.08)
    titles(fig, "Most of the “losers stay losers” result comes from mislabelled data",
           "Share of fund moves, as published and with only the 31 series whose returns match a real scheme (re-ranked)")
    for ax, (row, column, title) in zip(axes, panels):
        for i, years in enumerate(HORIZONS):
            for shift, source, colour in ((-.19, published, PALE), (.19, checked, BLUE)):
                value = source[years].loc[row, column]
                ax.bar(i + shift, value, width=.34, color=colour)
                ax.text(i + shift, value + 1.3, f"{value:.1f}", ha="center", fontsize=10.5,
                        bbox={"facecolor": "white", "edgecolor": "none", "pad": 1}, zorder=4)
        ax.axhline(25, color=INK, lw=1, ls=(0, (4, 3)), zorder=3)
        ax.set_title(title, fontsize=11.5, loc="left", pad=10)
        ax.set_xticks(range(3), [f"{y}-year" for y in HORIZONS])
        ax.set(ylim=(0, 56), yticks=[])
        ax.tick_params(length=0)
        ax.spines["left"].set_visible(False)
    handles = [Rectangle((0, 0), 1, 1, color=PALE), Rectangle((0, 0), 1, 1, color=BLUE),
               plt.Line2D([], [], color=INK, lw=1, ls=(0, (4, 3)))]
    fig.legend(handles, ["Published, all 66 labels (%)", "Matched series only (%)", "25%, what chance would give"], loc="upper left",
               bbox_to_anchor=(.033, .865), ncols=3, frameon=False, fontsize=10.5, handlelength=1.6, handleheight=1)
    save(fig, "with-and-without-mislabelled.png")


def label_check():
    published = fund_returns(1)
    cases = [("Axis Large & Mid Cap Fund - Regular Plan - Growth", 145112, "Axis Large & Mid Cap (match)"),
             ("SBI BlueChip Fund - Direct Plan - Growth", 119598, "SBI Bluechip (mismatch)"),
             ("Aditya Birla Sun Life Frontline Equity Fund - Direct Plan - Growth", 119528, "Aditya Birla Frontline (mismatch)")]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.8), sharey=True)
    fig.subplots_adjust(left=.055, right=.98, top=.66, bottom=.1, wspace=.07)
    titles(fig, "Some labels do not belong to the returns beside them",
           "1-year return (%) by start month: what the workbook holds against the scheme its label names on mfapi.in")
    for ax, (fund, code, title) in zip(axes, cases):
        actual = block_returns(month_start_nav(daily_nav(fetch_scheme(code))), 1)
        actual = actual["2014-01":"2024-07"]
        book = published[fund].dropna()
        ax.axhline(0, color=GRID, lw=1, zorder=0)
        ax.plot(actual.index.to_timestamp(), actual, color=PALE, lw=4.5, solid_capstyle="round")
        ax.plot(book.index.to_timestamp(), book, color=BLUE, lw=1.8)
        ax.set_title(title, fontsize=11.5, loc="left", pad=8)
        ax.set_xlim(pd.Timestamp("2014-01-01"), pd.Timestamp("2024-09-01"))
        ax.set_xticks([pd.Timestamp(f"{y}-01-01") for y in (2014, 2017, 2020, 2023)], ["2014", "2017", "2020", "2023"])
        ax.tick_params(length=0)
        ax.spines["left"].set_visible(False)
    handles = [plt.Line2D([], [], color=BLUE, lw=2), plt.Line2D([], [], color=PALE, lw=4.5)]
    fig.legend(handles, ["In the workbook", "Scheme named by the label, from the API"], loc="upper left",
               bbox_to_anchor=(.033, .86), ncols=2, frameon=False, fontsize=10.5)
    save(fig, "label-check.png")


def coverage():
    fig, ax = plt.subplots(figsize=(9, 4.4))
    fig.subplots_adjust(left=.07, right=.86, top=.76, bottom=.14)
    titles(fig, "How many fund series each transition ranks",
           "Counted at each first-block start month. Longer blocks need longer histories, so they stop earlier.", gap=.075)
    for years, colour in zip(HORIZONS, (BLUE, ORANGE, "#00b894")):
        sizes = ranking(years).groupby("start").size()
        dates = pd.PeriodIndex(sizes.index, freq="M").to_timestamp()
        ax.plot(dates, sizes, color=colour, lw=2)
        ax.text(dates[-1] + pd.Timedelta(days=40), sizes.iloc[-1] - (4 if years == 5 else 0),
                f"{years}-year blocks", va="center", fontsize=10.5)
    ax.set(ylim=(0, 62), ylabel="Fund series", xlabel="Start of the first block")
    ax.grid(axis="y", color=GRID, lw=.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.spines["left"].set_visible(False)
    save(fig, "coverage.png")


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    for draw in (matrices, with_and_without, label_check, coverage, fund_moves, sliding_blocks, matrix_by_year):
        draw()
