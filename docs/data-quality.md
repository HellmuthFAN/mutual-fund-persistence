# Data quality: 35 of the 66 fund labels are wrong

While these docs were being written, every fund label was compared with the live API. **31 labels match a real large-cap or large & mid-cap scheme. 35 do not.** This changes one of the study's three findings and weakens another.

The published workbooks and report have not been changed.

## What the problem looks like

![Workbook returns against the real scheme for three labels](../assets/label-check.png)

- **Axis Large & Mid Cap** follows the real fund exactly, as it should.
- **"SBI BlueChip"** never has a losing year, even through the 2020 crash. The real fund fell by more than 20% in its worst year.
- **"Aditya Birla Frontline Equity"** never moves more than 0.4% in any year. No equity fund does that.

Other signs in the workbook:

- "Quantum Long Term Equity Value (Regular)" shows 1-year returns above 10,000%.
- Two plans of one fund can differ widely. From 2017 to 2020, "UTI Large & Mid Cap" returned 8.1% a year as Regular and 2.7% as Direct. Both plans hold the same portfolio, and Direct should be slightly *higher*.

**Likely cause:** the wrong scheme codes were used for these labels. Steady returns suggest debt funds. Flat NAVs suggest plans that pay out all their income. The actual schemes behind the 35 labels have not been identified, so this is an inference.

## How labels were checked

1. Take a label's published 1-year returns.
2. Download the scheme it should be, and compute the same returns.
3. Call it a match if the median gap is under 0.005 percentage points.

For labels that failed, returns were also compared with 348 equity-type schemes from the same fund houses. None matched.

| Result | Labels |
|---|---:|
| Match | 31 |
| Mismatch | 33 |
| No scheme with that name on the API | 2 |

Some of the 31 have the wrong *name* but still suit the study. For example, "Tata Large Cap" holds Tata Large & Mid Cap returns, and "Mirae Asset Large Cap (Direct)" holds Axis Large Cap returns. All 66 results are in [`results/scheme_check.csv`](../results/scheme_check.csv).

## What it does to the findings

The same method was rerun on the matched series only, with quartiles recalculated among them.

![Published results beside results from matched series only](../assets/with-and-without-mislabelled.png)

| Finding | Published (1Y / 3Y / 5Y) | Matched only (1Y / 3Y / 5Y) | Verdict |
|---|---|---|---|
| Past winners don't reliably repeat (Q1→Q1) | 31.0 / 19.7 / 25.4% | 32.3 / 16.0 / 30.7% | **Broadly holds.** No consistent edge |
| Losers stay losers (Q4→Q4) | 38.9 / 46.7 / 49.7% | 29.8 / 28.7 / 11.4% | **Does not hold.** Close to chance at 1 and 3 years, and reversed at 5 |
| Q3 is the best route to Q1 | 23.4 / 33.5 / 32.1% | 25.7 / 29.8 / 25.7% | **Weak.** Still the likeliest start for reaching Q1 at 3 years, but not at 1 or 5 |

Why Q4 changes so much: a series that barely grows ranks last in almost every multi-year block. Mismatched labels account for 562 of the 603 Q4→Q4 moves at 1 year, 363 of 364 at 3 years, and all 90 at 5 years.

## Limits of this check

- The matched group is small: 31 series from 18 labelled funds at 1 year, 29 series at 3 years and 23 at 5 years.
- The 5-year figures rest on 411 moves that all cover nearly the same decade. Don't read much into 11.4%.
- Matched-only results are a stress test, not a corrected study. That would need the right scheme codes for all 66 labels and a full rerun.

## Reproduce it

```bash
python scripts/check_scheme_codes.py
```
