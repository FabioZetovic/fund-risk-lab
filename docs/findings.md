# Findings: funds where the KID risk class differs from measured volatility

Snapshot: 2026-11-25 (asOf 2026-11-24). Funds analysed: 73 (open, at least 750 daily prices).
In 66 of 73 funds the KID SRI equals the class implied by measured weekly volatility.
The 7 funds below differ by one class. Each case is reviewed on its own.

Measured class: annualised weekly volatility mapped to the MRM bands in
Delegated Regulation (EU) 2017/653, Annex II, point 2. This is a simpler
measure than the regulation's VaR-equivalent volatility, so small
differences near a band boundary are expected.

---

## 1. ZB Adaptive Balanced (mixed): KID SRI 3, measured class 2

| Volatility | Max drawdown | Monthly VaR 95% | History |
|---|---|---|---|
| 4.9% | −13.7% | −3.0% | 6 years |

The fund's measured volatility is 4.9%, only 0.1 percentage points below
the 5% boundary between SRI 2 and SRI 3. Its maximum drawdown (−13.7%) is
milder than the typical SRI 2 fund, and its monthly VaR (−3.0%) lies
between typical SRI 2 and SRI 3 values. Nothing here suggests the fund is
riskier than its peers. We treat the one-class gap to the official SRI 3
as a borderline case: with the regulation's method (daily prices, a
five-year window, Cornish-Fisher adjustment) the volatility could easily
cross 5%.

---

## 2. ZB World Brands Select (equity): KID SRI 4, measured class 3

| Volatility | Worst week | Max drawdown | Monthly VaR 95% | History |
|---|---|---|---|---|
| 8.2% | −5.2% | −21.3% | −5.0% | 6 years |

The fund's measured volatility is 8.2%, which falls in SRI 3 and is 3.8
percentage points below the 12% boundary, so this is not a borderline
case. Its other measures look more like an SRI 4 equity fund: the maximum
drawdown (−21.3%) is close to the typical SRI 4 equity fund (−24.3%) and
far from the typical SRI 3 (−13.5%), and its monthly VaR (−5.0%) lies
between the two, slightly closer to SRI 4.

Two patterns help explain why volatility alone understates this fund's risk.
First, it usually moves calmly (a typical weekly move of about 1.1%) but
has occasional sharp drops: its three worst weeks were −4.7% to −5.2%,
roughly four to five times a typical week. The regulation's Cornish-Fisher
adjustment raises the risk measure for exactly this kind of fat left tail.
Second, four of its five worst weeks came in 2022, so the losses built on
each other: the fund fell 21.3% from its peak in August 2021 to its low in
September 2022 and only regained that peak in January 2025, about three and
a half years after it. Volatility does not depend on the order of returns;
drawdown does. Taken together, the measured data are consistent with the
official SRI 4.
