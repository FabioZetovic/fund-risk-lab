# fund-risk-lab

[![tests](https://github.com/FabioZetovic/fund-risk-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/FabioZetovic/fund-risk-lab/actions/workflows/tests.yml)

**Does the official risk class of Croatian retail investment funds match how much they actually moved?**

Python · pandas · pytest · 80 tests · EU PRIIPs regulation

> Information only, not investment advice. The project does not claim that any fund or bank labels risk incorrectly; it describes the gap between risk measured from prices and the class printed in the KID.

## In short

| Funds analysed | Same class as measured | Differ by one class | Worst bond fund, 2022 |
|:---:|:---:|:---:|:---:|
| **73** | **66** | **7** | **−20.5%** |

**What I did.** Measured each fund's risk from six years of its own prices (volatility, maximum drawdown, VaR) and compared it with its official risk class.

**Most classes match.** 66 of 73 funds land in the same class. The other 7 are one class apart, most of them right next to a class boundary.

**Every gap has a reason.** Three come from measuring on daily vs weekly prices, confirmed with the regulation's own formula. In the rest, the official class is always the *higher* one, which fits rules prices cannot show.

**One hypothesis failed.** I expected the regulation's adjustment for sudden crashes to explain two funds. I computed it; it did not.

**2022 bonds.** Funds with the same risk class ended the year anywhere from +0.1% to −17.7%. Bond maturity separated them far better than the class.

## Contents

| | Section | What's inside |
|:---:|---|---|
| 1 | [Background](#background) | what the SRI is and how the regulation calculates it |
| 2 | [How risk was measured](#how-risk-was-measured) | volatility step by step, drawdown, VaR |
| 3 | [Findings](#findings) | the three results, with charts |
| 4 | [Data](#data) | source, which funds, cleaning |
| 5 | [Method](#method) | every step in order |
| 6 | [Limitations](#limitations) | what this analysis cannot tell |
| 7 | [Reproduce](#reproduce) | run it yourself |
| 8 | [Project layout](#project-layout) | where the code lives |

---

## Background

### What is the SRI?

Every investment fund sold to retail investors in the EU must publish a **Key Information Document (KID)**: a two-to-three page summary. It includes the **Summary Risk Indicator (SRI)**, a number from 1 (lowest risk, e.g. a money market fund) to 7 (highest risk).

### How is it calculated?

The rules are in Commission Delegated Regulation (EU) 2017/653, Annex II (consolidated text `02017R0653-20230101`). For an ordinary fund:

1. Take five years of daily prices.
2. Estimate a "bad case" loss over the recommended holding period (the loss exceeded in only 1 of 40 cases), adjusted for lopsided returns and extreme days (the **Cornish-Fisher** correction).
3. Turn that into a volatility-like number, the **VaR-equivalent volatility (VEV)**, and place it in a band:

| Class | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| VEV | < 0.5% | 0.5–5% | 5–12% | 12–20% | 20–30% | 30–80% | ≥ 80% |

4. Combine it with a credit risk score (relevant for some bond products).
5. The manager **may raise** the result if they think it understates the risks (point 52a), but may not lower it. Funds that can change their mix freely are rated on the riskiest mix they are allowed to hold (point 14).

## How risk was measured

I calculated three risk measures for every fund. Volatility is the main one, because the official class is built on it; drawdown and VaR give context where volatility alone does not tell the whole story.

| Measure | Question it answers | Calculated from |
|---|---|---|
| **Volatility** | How much does the fund typically swing? | weekly returns |
| **Maximum drawdown** | What was the deepest fall from a peak? | daily prices |
| **VaR 95%** | How bad is a "normally bad" month? | monthly returns |

### Volatility, step by step

Volatility is how much a fund's returns typically move around their average, expressed per year.

1. **One price per week.** For each fund and each Monday-to-Sunday week, take the last real price. Weeks with no price are skipped; nothing is filled in.
2. **Weekly returns.** The change from one week to the next: `price this week / price last week − 1`. A return across a missing week is dropped, because it would cover two weeks.
3. **Standard deviation.** How far the weekly returns typically are from their average (sample standard deviation, dividing by n − 1).
4. **Annualise.** Multiply by √52 ≈ 7.2. Not by 52: good and bad weeks partly cancel out, so the spread grows with the square root of time.

Worked example with six weekly prices, 100, 102, 101, 104, 103, 105:

| Step | Result |
|---|---|
| Weekly returns | +2.00%, −0.98%, +2.97%, −0.96%, +1.94% |
| Average | +0.99% |
| Standard deviation (weekly) | 1.84% |
| × √52 = annual volatility | **13.3%** |

**Why weekly and not daily?** Funds publish prices unevenly. 60 of 116 funds also publish on weekends, some repeat the same price for days (up to 37% of days unchanged), and the longest gap without a price is 17 days. An unchanged price counts as a day with zero movement and makes a fund look calmer than it is. One price per week gives every fund the same grid.

**Why it can be compared with the SRI:** when returns behave "normally", the regulation's VEV equals plain annual volatility, so both fit the same bands.

### Maximum drawdown

The largest fall from a previous peak to a later low. For prices 100, 120, 90, 110, 130 the peak is 120, the low after it is 90, so the drawdown is 90 / 120 − 1 = **−25%**. It is calculated on daily prices, because weekly prices could miss the true low. Volatility does not care in which order good and bad weeks come; drawdown does, so a run of losses shows up here even when volatility looks moderate.

### VaR 95%

The monthly return that the fund beat in 95% of past months: a threshold for a "normally bad" month, not the worst month. Calculated by sorting all monthly returns and taking the one at the 5% mark (an actual observed month, never an interpolated value). At least 20 months are required.

### How the three were used together

Where the class from volatility matched the KID, nothing more was needed. Where it did not, the fund's drawdown, VaR and worst week were compared with typical funds **of the same type and the same KID class**. For example, ZB World Brands Select measures 8.2% volatility (class 3), but its other measures look like class 4:

| | ZB World Brands Select | Typical class 3 equity fund | Typical class 4 equity fund |
|---|---|---|---|
| Volatility | 8.2% | 8.9% | 14.2% |
| Max drawdown | −21.3% | −13.5% | −24.3% |
| Monthly VaR 95% | −5.0% | −3.3% | −6.5% |

So volatility alone understates how this fund has behaved, even though it puts the fund firmly in class 3.

## Findings

### 1. The official class matches measured volatility for 66 of 73 funds

![KID risk class vs measured volatility](docs/charts/sri_vs_volatility.png)

Each dot is one fund; dashed lines are the class boundaries. Blue dots fall in the band of their official class. The 7 orange dots differ by one class, and 5 of them sit within about one percentage point of a boundary: fund 1, for example, measures 4.9% against a 5% boundary.

### 2. Seven funds differ, for five different reasons

![Seven differing funds: weekly volatility vs VEV](docs/charts/mismatches_weekly_vs_vev.png)

The blue ring is my weekly measure; the orange dot is the regulation's VEV computed from the same fund's daily prices.

| # | Fund | KID / measured | Reason |
|---|---|---|---|
| 1 | ZB Adaptive Balanced | 3 / 2 | **Boundary.** 4.9% vs a 5% boundary; small method differences decide the class. |
| 2 | ZB World Brands Select | 4 / 3 | Drawdown (−21%) and VaR look like class 4, but even the regulation's formula gives 3. **Not explained by prices.** |
| 3 | Erste Multi Asset | 2 / 3 | **Unchanged prices.** On 16% of days the price does not move (it also publishes on weekends), which pulls daily volatility down to 4.4%. |
| 4 | Eurizon HR Equity World | 4 / 3 | Sharp 7-week fall in spring 2025, but the regulation's formula still gives 3. **Not explained by prices.** |
| 5 | Eurizon MS 20 | 2 / 3 | **Prices react a day late.** It invests in other funds, so part of each move shows up the next day; daily volatility (3.8%) understates it. |
| 6 | Eurizon Flexible Equity Strategy | 4 / 3 | **Flexible fund.** Rated on what it may hold (up to mostly equities), not on how cautiously it was run. |
| 7 | Eurizon Equity China A | 5 / 4 | **Boundary and method.** 18.9% weekly, 20.1% daily, which crosses into class 5. |

What the regulation's formula showed:

- It **reproduces the official class** for funds 3, 5 and 7, so their gaps come from measuring on daily rather than weekly prices, not from the funds behaving differently.
- The **Cornish-Fisher correction is tiny** for every fund: it moved VEV by a few hundredths of a percentage point. Its terms are divided by the number of days in the holding period, which is in the hundreds or thousands. I had expected it to explain funds 2 and 4; it does not.
- Where the formula does not reproduce the official class (6 of 73 funds), the official class is **always one higher, never lower**. That fits the rules prices cannot show: a manager may raise the SRI, and flexible funds are rated on what they may hold. Without the funds' own documentation I cannot say which applies.

### 3. Bond funds in 2022: the class did not separate the losses

![Bond funds in 2022](docs/charts/bonds_2022.png)

When interest rates rise, existing bonds that pay the old, lower rate lose value. In 2022 the ECB raised rates quickly, and bond funds fell, most of them reaching their low in October 2022.

| KID SRI | Funds | Median 2022 return | Range |
|---|---|---|---|
| 1 | 1 | −0.7% | |
| 2 | 14 | −11.5% | +0.1% to −17.7% |
| 3 | 4 | −13.7% | −9.8% to −20.5% |

- SRI 2 is a wide band (0.5% to 5% volatility). It holds both very calm funds (ZB eplus: volatility 0.7%, 2022 +0.1%) and much more volatile ones (Erste BOND: volatility 4.8%, 2022 −16.5%).
- The median SRI 3 fund lost only about 2 percentage points more than the median SRI 2 fund.
- What separated the losses was **maturity**: the short-term bond funds lost the least (−0.7% to −4.7%), because their bonds mature soon and can be replaced by new ones at the higher rates.

Every case is written up in detail in [docs/findings.md](docs/findings.md).

## Data

- Source: the public BirajFond API (`birajfond.com/api/funds`), one snapshot downloaded on 2026-11-25 (prices up to 2026-11-24).
- 116 funds from 6 banks, daily prices from December 2020, the KID SRI with its source and date, and the recommended holding period.
- Analysed set: funds open to new investment with at least 750 daily prices (about three years): **N = 73** (SRI 1: 3, SRI 2: 27, SRI 3: 25, SRI 4: 17, SRI 5: 1). SRI 1 and SRI 5 have too few funds for conclusions.
- Most SRI values come from PRIIPs KIDs; 8 analysed funds use a copy of the manager's document. The source is kept as a column.
- Missing prices are never filled or interpolated. Five prices (two episodes of a jump followed by an immediate reversal) were excluded by hand as data errors, each with a written reason, in [data/exclusions.csv](data/exclusions.csv). One of them was checked against the manager's own published price data.

## Method

1. **Weekly returns.** Last real price of each Monday-to-Sunday week; weeks without a price are dropped, and so is any return across a missing week (it would be a two-week return).
2. **Volatility.** Sample standard deviation of weekly returns × √52.
3. **Measured class.** Volatility placed in the regulation's bands.
4. **Context measures.** Maximum drawdown (largest fall from a peak) on daily prices; historical VaR 95% on monthly returns (lower quantile, at least 20 months); worst single week.
5. **Review.** Each differing fund compared with funds of the same type and SRI: distance to the boundary, context measures, daily vs weekly.
6. **The regulation's measure.** VEV as in Annex II points 11–13: daily log returns over the five years to the KID date, Cornish-Fisher VaR at 97.5% over the recommended holding period.
7. **2022.** Return and drawdown from the last price of 2021 to the last price of 2022, for bond funds that existed before 2022.

All metric functions have known-answer tests (80 tests, `pytest`), for example: constant prices give zero volatility, prices 100 → 120 → 90 give a −25% drawdown, and VEV equals plain volatility for normal returns.

## Limitations

- The SRI values are from current KIDs (2025–2026). Their five-year window already includes 2022, so the project cannot test whether the class shown at the end of 2021 anticipated 2022.
- Measured volatility covers December 2020 to November 2026, which is not each KID's own window.
- Credit risk, the flexible-fund rule and a manager's right to raise the class are not visible in prices, so some gaps stay unexplained.
- The VEV assumes the number of periods per year equals how many prices a fund published, and reads the holding period from the KID text.
- Historical VaR on monthly data rests on only 3–4 observations in the tail.
- Prices of distributing funds drop on payout; this was not adjusted.
- One snapshot, one point in time: every number here comes from `data/raw/funds_2026-11-25.json`. A newer snapshot will give different numbers.

## Reproduce

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12.

```powershell
uv sync
uv run pytest
```

### Reproduce the numbers in this README

The snapshot behind this README is `data/raw/funds_2026-11-25.json`. Pass it with `--snapshot` to get exactly these charts and tables:

```powershell
uv run python scripts/make_charts.py --snapshot data/raw/funds_2026-11-25.json
```

```powershell
uv run python scripts/export_excel.py --snapshot data/raw/funds_2026-11-25.json
```

`make_charts.py` redraws `docs/charts/`. `export_excel.py` writes `output/fund_risk_table.xlsx` with sheets `analysed`, `mismatches` and `all_funds`, filters on every column and the funds whose KID class differs highlighted.

### Run on up-to-date data

Download a new snapshot (one request; saved as `data/raw/funds_<date>.json`):

```powershell
uv run python scripts/explore_api.py
```

Without `--snapshot`, both scripts use the newest file in `data/raw/`:

```powershell
uv run python scripts/export_excel.py
```

The numbers will differ from this README; that is expected, since prices and KIDs change over time.

## Project layout

| Path | Contents |
|---|---|
| `src/fund_risk_lab/data.py` | load a snapshot into `funds` and `prices` tables; hand-reviewed price exclusions |
| `src/fund_risk_lab/returns.py` | weekly and monthly returns (last real price per period, nothing filled) |
| `src/fund_risk_lab/metrics.py` | volatility, max drawdown, historical VaR, MRM class bands, VEV (Cornish-Fisher) |
| `src/fund_risk_lab/analysis.py` | one row per fund: KID class next to measured risk; 2022 window; VEV per fund |
| `scripts/` | download a snapshot, draw charts, export to Excel |
| `data/exclusions.csv` | prices excluded as data errors, each with a reason |
| `docs/findings.md` | fund-by-fund review and the 2022 bond results |
| `notes/` | study notes (Croatian) |
