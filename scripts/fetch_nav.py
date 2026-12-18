"""Fetch one fund's NAV history from mfapi.in and turn it into block returns.

This is a documented re-implementation of the study's fetch step. The original
project script is not in this repository; the conventions below were recovered by
matching API output against the published workbooks (see docs/data.md).

Usage:
    python scripts/fetch_nav.py 100033                # summary and recent blocks
    python scripts/fetch_nav.py 100033 --years 3      # 3-year blocks
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import pandas as pd
import requests

API = "https://api.mfapi.in/mf/{code}"
CACHE = Path(__file__).resolve().parent.parent / ".cache" / "nav"


def fetch_scheme(code: int | str, refresh: bool = False) -> dict:
    """Return the raw API response for one scheme, cached on disk after the first call."""
    path = CACHE / f"{code}.json"
    if refresh or not path.exists():
        for attempt in range(4):
            try:
                response = requests.get(API.format(code=code), timeout=40)
                response.raise_for_status()
                payload = response.json()
                break
            except (requests.RequestException, ValueError):
                if attempt == 3:
                    raise
                time.sleep(2 * (attempt + 1))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload), encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))


def daily_nav(payload: dict) -> pd.Series:
    """Parse the API's string dates and NAVs into a date-sorted series."""
    frame = pd.DataFrame(payload["data"])
    nav = pd.to_numeric(frame["nav"], errors="coerce")
    nav.index = pd.to_datetime(frame["date"], format="%d-%m-%Y")
    nav = nav.sort_index()
    return nav[nav > 0]


def month_start_nav(nav: pd.Series) -> pd.Series:
    """Keep the first NAV published in each calendar month."""
    return nav.groupby(nav.index.to_period("M")).first()


def block_returns(monthly: pd.Series, years: int) -> pd.Series:
    """CAGR (%) of every block of `years`, indexed by the block's start month."""
    end = monthly.copy()
    end.index = end.index - 12 * years
    return (((end / monthly) ** (1 / years) - 1) * 100).dropna()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("code", help="AMFI scheme code, e.g. 100033")
    parser.add_argument("--years", type=int, default=1, choices=(1, 3, 5))
    args = parser.parse_args()

    payload = fetch_scheme(args.code)
    nav = daily_nav(payload)
    returns = block_returns(month_start_nav(nav), args.years)
    print(payload["meta"]["scheme_name"])
    print(f"{len(nav):,} daily NAVs, {nav.index[0].date()} to {nav.index[-1].date()}")
    print(f"\nLast five {args.years}-year blocks (start month, CAGR %):")
    print(returns.tail().round(2).to_string())
