# Mutual Fund Performance Persistence

**If a fund did well in the past, will it do well next?** This study ranks Indian large-cap and large & mid-cap mutual funds over 1, 3 and 5-year periods from 2014 to 2025, then checks where each fund lands in the period that follows.

> Internship project at **Agreya Capital Advisors** (2025).

![Animation: 29 funds moving from their first 3-year quartile to their next 3-year quartile](assets/fund-moves.gif)

*Each dot is a fund. Q1 is the best-performing quarter of funds and Q4 the worst.*

## What we found

| Finding | Published result | After the data check |
|---|---|---|
| **Past winners don't reliably repeat.** Top funds stayed on top 31.0%, 19.7% and 25.4% of the time (1, 3 and 5 years). Chance is 25% | No consistent edge | Broadly holds |
| **Losers stay losers.** Bottom funds stayed at the bottom 38.9%, 46.7% and 49.7% of the time | Strong effect | **Does not hold** |
| **Third-quartile funds had the best odds of reaching the top** at 3 and 5 years (33.5% and 32.1%) | Moderate effect | Weak |

> [!WARNING]
> **35 of the 66 fund labels don't match the returns beside them**, most likely because of wrong scheme codes. Nearly all of the "losers stay losers" result comes from those labels. The original workbooks and report are unchanged. [See the evidence](docs/data-quality.md).

![Published results beside results from correctly matched series only](assets/with-and-without-mislabelled.png)

*This is a study of past data, not investment advice.*

## How it works

```mermaid
flowchart LR
    A["mfapi.in<br/>daily NAVs"] --> B["First NAV<br/>of each month"]
    B --> C["Return over each<br/>1, 3 or 5-year block"]
    C --> D["Rank funds<br/>Q1 to Q4"]
    D --> E["Compare with<br/>the next block"]
    E --> F["Transition<br/>matrix"]
```

1. **Get the prices.** Daily net asset values (NAVs) come from [mfapi.in](https://www.mfapi.in/), a free public API. Nothing is scraped from web pages.
2. **Measure returns.** Each fund's yearly growth rate (CAGR) is worked out over blocks of 1, 3 and 5 years.
3. **Rank.** In each block, funds are split into four equal groups.
4. **Compare.** Each fund's group is checked again in the block that follows.
5. **Count.** All the moves go into one table per horizon.

The blocks then slide forward a month and the comparison repeats:

![Animation: two back-to-back 3-year blocks sliding along a fund's NAV history](assets/sliding-blocks.gif)

## The results in full

Rows show where funds started and columns show where they ended. If past rank meant nothing, every cell would be about 25%.

![Published transition matrices for 1, 3 and 5-year blocks](assets/transition-matrices.png)

<details>
<summary><b>Watch the 1-year matrix change from 2016 to 2025</b></summary>

![Animation: published 1-year transition matrix for each ending year](assets/matrix-by-year.gif)

The pattern shifts a lot from year to year, so no single year should be read as a rule.

</details>

## Documentation

| Guide | What it answers |
|---|---|
| [Data](docs/data.md) | Where prices come from, how they're fetched and used, and what every file and column means |
| [Method](docs/methodology.md) | Each step with worked examples, and the study's limits |
| [Data quality](docs/data-quality.md) | Which labels are wrong, how that was tested and what it changes |
| [Glossary](docs/glossary.md) | Plain definitions: NAV, CAGR, quartile, Direct plan and more |
| [Project report](report/mutual-fund-persistence-report.docx) | The original internship report (Word) |

## What's in the repository

```
results/   Excel workbooks with every fund ranking and matrix, plus the label check
report/    Original project report
docs/      Guides listed above
assets/    Charts and animations
data/      Scheme code each label was tested against
scripts/   Code for the charts, the label check and a sample API fetch
```

The original analysis script is not included. The scripts here work from its published workbooks.

## Run it yourself

```bash
pip install -r requirements.txt
python scripts/fetch_nav.py 100033 --years 3    # fetch one fund and show its 3-year returns
python scripts/check_scheme_codes.py            # test every fund label against the API
python scripts/build_visuals.py                 # redraw all charts and animations
```

## Team

**Riyan Patil**, Achala and Alistair, at Agreya Capital Advisors.

Built with Python, pandas, requests and matplotlib. Released under the [MIT License](LICENSE).
