# Mutual Fund Performance Persistence — Quartile Transition Matrices

Does a fund's **past** performance predict its **future** performance? This study
tests performance persistence for Indian **large- & mid-cap mutual funds** using
**sequential block quartile transition matrices**, built on NAV history from the
public [mfapi.in](https://www.mfapi.in/) API.

> Internship project at **Agreya Capital Advisors** (2025).

---

## Method

1. **Data** — pulled NAV history for large- & mid-cap funds from the mfapi.in API,
   from 2014 onward (allowing a developing fund universe).
2. **Rolling returns** — computed annualised returns (CAGR) over **1-, 3-, and
   5-year** blocks.
3. **Quartile ranking** — within each block, ranked all eligible funds by CAGR and
   split into quartiles:
   - **Q1** top 25% · **Q2** above median · **Q3** below median · **Q4** bottom 25%
4. **Transition matrices** — counted each fund's quartile move between **consecutive,
   non-overlapping** blocks (e.g. `[2014–2017]` vs `[2017–2020]`), producing
   per-transition probability matrices and **aggregated** matrices per horizon.

*Libraries: `requests`, `pandas`, `datetime`, `dateutil`.*

---

## Key findings

Persistence of the top quartile (Q1→Q1) versus a 25% random baseline, the bottom
quartile (Q4→Q4), and the strongest upward path (Q3→Q1):

| Horizon | Q1 stays Q1 | vs. random (25%) | Q4 stays Q4 | Best path up (Q3→Q1) |
|--------:|:-----------:|:----------------:|:-----------:|:--------------------:|
| 1-year  | **31.0%**   | ≈ random         | 38.9%       | —                    |
| 3-year  | **19.7%**   | **worse**        | 46.7%       | 33.5%                |
| 5-year  | **25.4%**   | = random         | 49.7%       | 32.1%                |

**Takeaways**
- **Past outperformance is not predictive.** Top-quartile persistence is no better
  than (and at the 3-year horizon, worse than) a coin-weighted random draw.
- **Underperformance is sticky.** Bottom-quartile persistence *rises* with horizon,
  reaching ~50% over 5 years — a strong signal to avoid chronic laggards.
- **The middle quartile holds the upside.** Q3 funds had the best odds (~32–34%) of
  jumping to Q1 — historically the most favourable bet for an investor.

---

## Repository layout

```
results/   Excel workbooks — per-fund ranking lists plus sequential and
           aggregate quartile transition matrices for the 1Y / 3Y / 5Y horizons
report/    full project report (methodology, observations, conclusion)
```

- `results/sequential_block_transition_report.xlsx` — sequential non-overlapping
  block transitions + overall aggregate matrix per horizon.
- `results/yearly_aggregate_report.xlsx` — yearly aggregate matrices per ending year.

---

## Team

Collaborative internship project at Agreya Capital Advisors — **Riyan Patil**,
Achala, and Alistair.

## Tech

Python · pandas · requests · mfapi.in (public NAV API)
