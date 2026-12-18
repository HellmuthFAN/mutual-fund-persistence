# The data: where it comes from and how it is used

## Source

All prices come from [mfapi.in](https://www.mfapi.in/), a free public API that serves the daily net asset values (NAVs) of Indian mutual funds. It needs no login or API key.

Strictly speaking nothing is scraped: the project calls a JSON API instead of reading web pages. Each scheme has a numeric code, and one request returns that scheme's full history.

```
GET https://api.mfapi.in/mf            → every scheme: code and name
GET https://api.mfapi.in/mf/100033     → one scheme: details and all daily NAVs
```

A response looks like this (shortened):

```json
{
  "meta": {
    "fund_house": "Aditya Birla Sun Life Mutual Fund",
    "scheme_code": 100033,
    "scheme_name": "Aditya Birla Sun Life Large & Mid Cap Fund - Regular Plan - GROWTH"
  },
  "data": [
    { "date": "DD-MM-YYYY", "nav": "a number, sent as text" }
  ]
}
```

## From raw NAV to a quartile

| Step | What happens | Why |
|---|---|---|
| 1. Choose schemes | A list of large-cap and large & mid-cap scheme codes was put together | The study compares funds of a similar type |
| 2. Download | One request per code returns the daily NAV history | Gives one price per business day |
| 3. Clean | Dates and NAVs are converted from text, sorted, and kept from January 2014 | The API sends text, newest first |
| 4. Thin to monthly | Only the **first NAV of each month** is kept | One consistent price per month |
| 5. Build blocks | A block runs from one month's first NAV to the first NAV 1, 3 or 5 years later | Gives comparable holding periods |
| 6. Compute CAGR | `(end NAV / start NAV) ^ (1 / years) − 1` | Puts all horizons on a per-year basis |
| 7. Rank | Funds in the same block are split into four equal groups, Q1 (best) to Q4 | Compares funds with each other, not with the market |
| 8. Pair blocks | Each fund's quartile in one block is paired with its quartile in the next | Gives one "fund move" |

![Two back-to-back 3-year blocks sliding along a real NAV history](../assets/sliding-blocks.gif)

Steps 1 to 3 and 5 to 8 are described in the [project report](../report/mutual-fund-persistence-report.docx). The first-NAV-of-the-month rule in step 4 is not. It was recovered by comparing API data with the workbooks: for the scheme above, it reproduces every published 3-year and 5-year return exactly.

## How much data

| | 1-year | 3-year | 5-year |
|---|---:|---:|---:|
| Fund labels | 66 | 56 | 45 |
| Transitions (pairs of blocks) | 115 | 67 | 19 |
| Fund series ranked in each transition | 48–57 | 46–51 | 43–45 |
| Fund moves counted | 6,069 | 3,199 | 829 |
| First block starts | Jan 2014 to Jul 2023 | Jan 2014 to Jul 2019 | Jan 2014 to Jul 2015 |

All horizons end in July 2025. The 66 labels cover 41 funds, because 25 appear twice: once as a Direct plan and once as a Regular plan.

![Number of fund series in each transition](../assets/coverage.png)

Funds join once they have enough history, so the group changes over time. The report calls this a "developing universe".

## What is in the files

**[`results/sequential_block_transition_report.xlsx`](../results/sequential_block_transition_report.xlsx)** and **[`results/yearly_aggregate_report.xlsx`](../results/yearly_aggregate_report.xlsx)**

| Sheet (one per horizon) | Workbook | Contents |
|---|---|---|
| `1Y_Ranking_List` | both (identical) | One row per fund move |
| `1Y_Sequential_Transitions` | sequential | One matrix for each pair of blocks |
| `1Y_Overall_Aggregate` | sequential | All moves added into one matrix |
| `1Y_Yearly_Aggregates` | yearly | One matrix for each ending year |

Columns in the ranking lists:

| Column | Meaning | Example |
|---|---|---|
| `transition_period` | The two blocks being compared | `[2014-01 to 2017-01] vs [2017-01 to 2020-01]` |
| `fund_name` | Label given to the series | `Tata Large Cap Fund - Direct Plan - Growth` |
| `return_p1`, `return_p2` | CAGR in the first and second block, in % | `18.79`, `13.87` |
| `quartile_p1`, `quartile_p2` | Quartile in the first and second block | `Q1`, `Q1` |

**Files added for checking**

| File | Contents |
|---|---|
| [`data/scheme_codes.csv`](../data/scheme_codes.csv) | The scheme code each label was tested against |
| [`results/scheme_check.csv`](../results/scheme_check.csv) | Result of that test for all 66 labels |

> **Read this before reusing the data.** 35 of the 66 fund labels do not match the returns beside them. See [Data quality](data-quality.md).

## Fetch it yourself

The original fetch script is not in this repository. [`scripts/fetch_nav.py`](../scripts/fetch_nav.py) is a short rewrite that follows the same rules:

```bash
pip install -r requirements.txt
python scripts/fetch_nav.py 100033 --years 3
```

Responses are saved in `.cache/`, so repeat runs don't call the API again.
