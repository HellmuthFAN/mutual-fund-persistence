# Method

The question: **if a fund ranked well in one period, did it rank well in the next?**

## 1. Measure each block

A block is a fixed stretch of 1, 3 or 5 years. Each fund's return over a block is its CAGR, the steady yearly rate that turns the start price into the end price.

*Example.* A NAV that goes from 100 to 150 over 3 years has a CAGR of (150 / 100)^(1/3) − 1 = **14.5% a year**.

## 2. Rank funds into quartiles

Within a block, all eligible funds are sorted by CAGR and cut into four equal groups.

| Quartile | Who is in it |
|---|---|
| **Q1** | Top 25% |
| **Q2** | Next 25%, above the median |
| **Q3** | Next 25%, below the median |
| **Q4** | Bottom 25% |

Ranking removes the market's overall rise or fall. A fund can lose money and still be Q1 if the others lost more.

## 3. Compare each block with the next

The second block starts where the first one ends, so the two share no days. Each fund gives one move, such as Q1 → Q3.

![29 funds moving from their first-block quartile to their second-block quartile](../assets/fund-moves.gif)

*The animation uses the latest 3-year transition and only the 29 series that passed the [label check](data-quality.md), re-ranked among themselves.*

Then both blocks slide forward one month and the comparison repeats.

## 4. Count moves into a matrix

Every move adds one to a 4 × 4 table: the row is the first quartile and the column is the second. Dividing each row by its total gives percentages.

*Example.* In the 1-year table, 1,537 moves started in Q1 and 477 of them ended in Q1. 477 / 1,537 = **31.0%**.

![Published transition matrices for 1, 3 and 5-year blocks](../assets/transition-matrices.png)

## 5. Read the matrix

- **Diagonal cells** (Q1→Q1, Q2→Q2 and so on) show persistence: funds that stayed where they were.
- **About 25%** is what you'd expect if past rank told you nothing.
- **Well above 25%** means that move was more common than chance.
- **Well below 25%** means it was less common.

## Limits of the method

- **Transitions overlap.** The two blocks in a pair never overlap, but the pairs start one month apart and share most of their days. The 19 five-year transitions describe nearly the same decade, so treat them as about one observation, not 19.
- **Some funds count twice.** Direct and Regular plans hold the same portfolio, so their ranks move together.
- **No significance test was run.** The study doesn't say how far from 25% a number must be before it is unlikely to be luck.
- **Closed funds may be missing.** The list was put together by hand. If closed or merged funds were left out, results lean towards survivors.
- **Costs and risk are only partly covered.** NAVs already include the expense ratio, but not exit loads or taxes, and funds are not adjusted for risk.
