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
