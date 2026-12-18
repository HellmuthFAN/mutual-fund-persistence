"""Compare each fund's published 1-year returns with the API scheme it should be.

Reads data/scheme_codes.csv (fund label -> scheme code to test) and writes
results/scheme_check.csv. A fund is a "match" when the median gap between its
published returns and the scheme's returns is under 0.005 percentage points.
"""
import pandas as pd

from common import ROOT, fund_returns
from fetch_nav import block_returns, daily_nav, fetch_scheme, month_start_nav

TOLERANCE = 0.005

published = fund_returns(1)
rows = []
for fund, code, why in pd.read_csv(ROOT / "data" / "scheme_codes.csv", dtype=str).itertuples(index=False):
    row = {"fund_name": fund, "scheme_code": code, "api_scheme_name": "", "windows_published":
           int(published[fund].count()), "windows_compared": 0, "median_gap_pp": None,
           "status": "no such scheme found"}
    if isinstance(code, str):
        payload = fetch_scheme(code)
        row["api_scheme_name"] = payload["meta"]["scheme_name"]
        actual = block_returns(month_start_nav(daily_nav(payload)), 1)
        pair = pd.concat([published[fund], actual], axis=1, join="inner").dropna()
        row["windows_compared"] = len(pair)
        if len(pair):
            gap = (pair.iloc[:, 0] - pair.iloc[:, 1]).abs().median()
            row["median_gap_pp"] = round(gap, 3)
            row["status"] = "match" if gap < TOLERANCE else "mismatch"
        else:
            row["status"] = "mismatch"  # published windows predate the scheme
    rows.append(row)

result = pd.DataFrame(rows).sort_values(["status", "fund_name"])
result.to_csv(ROOT / "results" / "scheme_check.csv", index=False)
print(result["status"].value_counts().to_string())
