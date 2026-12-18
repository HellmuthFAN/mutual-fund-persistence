"""Read the published workbooks. Shared by the other scripts."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SEQUENTIAL = ROOT / "results" / "sequential_block_transition_report.xlsx"
YEARLY = ROOT / "results" / "yearly_aggregate_report.xlsx"
QUARTILES = ["Q1", "Q2", "Q3", "Q4"]
HORIZONS = (1, 3, 5)


def ranking(years: int) -> pd.DataFrame:
    """Ranking list for one horizon, with block boundaries split into columns."""
    frame = pd.read_excel(SEQUENTIAL, sheet_name=f"{years}Y_Ranking_List")
    parts = frame["transition_period"].str.extract(r"\[(\S+) to (\S+)\] vs \[(\S+) to (\S+)\]")
    parts.columns = ["start", "middle", "start2", "end"]
    return frame.join(parts)


def counts(frame: pd.DataFrame) -> pd.DataFrame:
    """4x4 table of quartile moves: rows = first block, columns = second block."""
    table = pd.crosstab(frame["quartile_p1"], frame["quartile_p2"])
    return table.reindex(index=QUARTILES, columns=QUARTILES, fill_value=0)


def percent(table: pd.DataFrame) -> pd.DataFrame:
    """Row percentages, so each row sums to 100."""
    return table.div(table.sum(axis=1), axis=0) * 100


def rerank(frame: pd.DataFrame) -> pd.DataFrame:
    """Re-assign quartiles using only the funds present in `frame`."""
    frame = frame.copy()
    for block in (1, 2):
        ranks = frame.groupby("transition_period")[f"return_p{block}"].rank(method="first")
        frame[f"quartile_p{block}"] = ranks.groupby(frame["transition_period"]).transform(
            lambda r: pd.qcut(r, 4, labels=["Q4", "Q3", "Q2", "Q1"]).astype(str))
    return frame


def fund_returns(years: int = 1) -> pd.DataFrame:
    """Published block returns as a table: start month x fund."""
    frame = ranking(years)
    first = frame[["fund_name", "start", "return_p1"]].set_axis(["fund", "start", "value"], axis=1)
    second = frame[["fund_name", "start2", "return_p2"]].set_axis(["fund", "start", "value"], axis=1)
    both = pd.concat([first, second]).drop_duplicates(["fund", "start"])
    table = both.pivot(index="start", columns="fund", values="value")
    table.index = pd.PeriodIndex(table.index, freq="M")
    return table


def matched_funds() -> set[str]:
    """Funds whose published returns match a real scheme (see docs/data-quality.md)."""
    check = pd.read_csv(ROOT / "results" / "scheme_check.csv")
    return set(check.loc[check["status"] == "match", "fund_name"])
