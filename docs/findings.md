# Findings: funds where the KID risk class differs from measured volatility

Snapshot: 2026-11-25 (asOf 2026-11-24). Funds analysed: 73 (open, at least 750 daily prices).
In 66 of 73 funds the KID SRI equals the class implied by measured weekly volatility.
The 7 funds below differ by one class. Each case is reviewed on its own.

Measured class: annualised weekly volatility mapped to the MRM bands in
Delegated Regulation (EU) 2017/653, Annex II, point 2. This is a simpler
measure than the regulation's VaR-equivalent volatility, so small
differences near a band boundary are expected.

"Typical" values are medians of funds of the same type (bond, mixed, equity)
with the same KID SRI.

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
roughly four to five times a typical week. Second, four of its five worst
weeks came in 2022, so the losses built on each other: the fund fell 21.3%
from its peak in August 2021 to its low in September 2022 and only regained
that peak in January 2025, about three and a half years after it.
Volatility does not depend on the order of returns; drawdown does.

Update after computing the regulation's VEV (see "Cornish-Fisher check"
below): the VEV is 8.07%, still SRI 3. Over a three-year holding period the
Cornish-Fisher correction is negligible, so the sharp drops do not lift the
regulation's measure either. The fund's drawdown and VaR look like SRI 4,
but its price history alone does not produce SRI 4 under the regulation's
formula. The official class may reflect inputs we do not have (for example
a manufacturer's decision to raise the SRI, Annex II point 52a); price data
cannot confirm which.

---

## 3. Erste MULTI ASSET (mixed): KID SRI 2, measured class 3

| Volatility (weekly) | Volatility (daily, 5 years to KID date) | Worst week | Max drawdown | Monthly VaR 95% |
|---|---|---|---|---|
| 5.2% | 4.35% | −3.8% | −19.3% | −4.4% |

The official SRI 2 matches volatility computed from daily prices, as the
regulation requires: over the five years before the KID date (2026-06-10)
it is 4.35%, below the 5% boundary. On 16% of days this fund's price does
not change (it also publishes prices on weekends), and those zero-change
days pull daily volatility down. From weekly prices the volatility is 5.2%,
and the maximum drawdown (−19.3%), monthly VaR (−4.4%) and worst week
(−3.8%) also look like a typical SRI 3 mixed fund (−16.4%, −3.7%, −3.8%).
The difference in class therefore comes from the way volatility is
measured, not from the fund behaving differently.

Method note: daily volatility here uses log returns over all published
prices in the five years to the KID date, annualised by the square root of
the number of observations per year (about 351), without the Cornish-Fisher
adjustment.

---

## 4. Eurizon HR Equity World fond (equity): KID SRI 4, measured class 3

| Volatility (weekly) | Volatility (daily, to KID date) | Worst week | Max drawdown | Monthly VaR 95% |
|---|---|---|---|---|
| 11.3% | 10.55% | −7.5% | −18.5% | −4.9% |

Weekly volatility is 11.3%, 0.7 percentage points below the 12% boundary,
and daily volatility (the regulation's price frequency) is 10.55%, so the
way volatility is measured does not explain the gap here; daily prices
move the fund further from SRI 4. The fund has occasional sharp drops: its
worst week (−7.5%) is about 4.7 times a typical week, and the whole
−18.5% drawdown happened in about 7 weeks in spring 2025 (peak February,
low April, back at the peak in October).

We expected the Cornish-Fisher adjustment to lift the regulation's measure
for such sudden drops. Computing it rejected that: the VEV is 10.60%, still
SRI 3 (see "Cornish-Fisher check" below). The fund's price history covers
4.85 of the five years before its KID date, and under the regulation's
formula it gives SRI 3. The official SRI 4 must come from something our
price data do not show (for example a manufacturer's decision to raise the
SRI, Annex II point 52a, or different data used for the missing months); we
cannot tell which.

---

## 5. Eurizon Manager Selection Fund – MS 20 (mixed, fund of funds): KID SRI 2, measured class 3

| Volatility (weekly) | Volatility (daily, 5 years to KID date) | Worst week | Max drawdown | Monthly VaR 95% |
|---|---|---|---|---|
| 5.3% | 3.8% | −2.5% | −17.2% | −3.4% |

Weekly volatility is 5.3%, 0.3 percentage points above the 5% boundary.
Most of the other measures look like a typical SRI 3 mixed fund: the
maximum drawdown (−17.2%) is deeper than the typical SRI 3 (−16.4%) and
the monthly VaR (−3.4%) is closer to SRI 3 (−3.7%) than to SRI 2 (−2.9%);
only the worst week (−2.5%) matches a typical SRI 2 fund.

Daily volatility, the regulation's price frequency, is 3.8%, inside SRI 2.
Unlike fund 3, this is not caused by unchanged prices (only 2% of days
have no change). The fund's price reacts with a delay: part of a market
move shows up the next day (daily returns have a lag-1 autocorrelation of
about 0.5), probably because it invests in other funds whose prices are
themselves published with a lag. Measured over longer steps the
volatility rises (1 day 3.8%, 2 days 4.7%, 5 days 5.5%). Scaling daily
volatility by the square root of time assumes that one day's return does
not depend on the previous day's, which does not hold here, so daily data
understate this fund's volatility. The difference in class comes from the
measurement method, not from the fund behaving differently.

---

## 6. Eurizon Fund – Flexible Equity Strategy (flexible mixed): KID SRI 4, measured class 3

| Volatility (weekly) | Volatility (daily, 5 years to KID date) | Worst week | Max drawdown | Monthly VaR 95% |
|---|---|---|---|---|
| 7.1% | 7.1% | −4.8% | −16.0% | −3.3% |

Volatility is 7.1% whether measured from weekly or daily prices, 4.9
percentage points below the 12% boundary, so neither the boundary nor the
measurement method explains the gap. The other measures also look like a
typical SRI 3 mixed fund (worst week −3.8%, drawdown −16.4%, VaR −3.7%).
It is the only mixed fund in the sample with SRI 4.

Measured on its price history, the fund behaves like SRI 3, but past prices
only show what the fund did, not what it is allowed to do. It is a flexible
fund that can change its share of equities, and in its latest monthly report
about 16% of assets were in short-term government bills and a money market
fund. For such funds the regulation (Annex II, point 14) uses the highest of
three VEVs: one from past prices, one from the fund's reference asset mix,
and one consistent with its risk limit. A fund that could hold mostly
equities would typically have volatility around that of an SRI 4 equity fund
(median 14.2% in this sample). A manufacturer may also raise the SRI on its
own (point 52a). Either would explain the official SRI 4; price data alone
cannot tell which, so confirming it would need the fund's prospectus.

---

## 7. Eurizon Fund – Equity China A (equity): KID SRI 5, measured class 4

| Volatility (weekly) | Volatility (daily, 5 years to KID date) | Worst week | Max drawdown | Monthly VaR 95% |
|---|---|---|---|---|
| 18.9% | 20.1% | −6.7% | −54.2% | −9.1% |

Annualised volatility from weekly returns is 18.9%, 1.1 percentage points
below the 20% boundary between SRI 4 and SRI 5. Measured from daily prices,
as the regulation requires, it is 20.1%, just inside SRI 5, so the official
class is consistent with the regulation's measurement method on a fund that
sits on the boundary. It is the only SRI 5 fund in the sample. Compared with
a typical SRI 4 equity fund, its volatility is 4.7 percentage points higher
(14.2%), its monthly VaR is worse (−9.1% vs −6.5%) and its maximum drawdown
is more than twice as deep (−54.2% vs −24.3%): it fell from a peak in
February 2021 to a low in February 2024 and is still about 40% below that
peak. Only its worst single week (−6.7%) is milder than the typical SRI 4
fund (−8.4%): the losses came as a long decline rather than sudden crashes.

---

# Bond funds in 2022

19 bond funds had a real price before 2022 (all open, all in the analysed
set). 2022 return: last price of 2021 to last price of 2022.

| KID SRI | Funds | Median 2022 return | Range |
|---|---|---|---|
| 1 | 1 | −0.7% | |
| 2 | 14 | −11.5% | +0.1% to −17.7% |
| 3 | 4 | −13.7% | −9.8% to −20.5% |

In 2022 the ECB raised interest rates quickly, and bond prices fall when
rates rise. Bond funds lost up to 17.7% (SRI 2) and 20.5% (SRI 3), with
most reaching their low in October 2022.

Funds with the same SRI 2 ended the year anywhere from +0.1% to −17.7%. SRI
2 covers a wide volatility band (0.5% to 5%), and the same class holds very
calm funds (ZB eplus: volatility 0.7%, 2022 +0.1%) and much more volatile
ones (Erste BOND: volatility 4.8%, 2022 −16.5%). The median SRI 3 fund lost
only about 2 percentage points more than the median SRI 2 fund, so the
class did not separate 2022 losses well. What did separate them was the
maturity of the bonds: the short-term bond funds lost the least (−0.7% to
−4.7%), because their bonds mature soon and can be replaced by new bonds at
the higher rates, while funds holding longer bonds are locked into the old,
lower rates for longer (duration).

Limitation: the SRI values are from current KIDs (dated 2025–2026), whose
five-year window already includes 2022. We therefore cannot test whether
the class shown to investors at the end of 2021 anticipated 2022, only how
the current class lines up with what happened. SRI 3 has only four funds.

---

# Cornish-Fisher check: the regulation's VEV

To test the explanations above, we computed the VaR-equivalent volatility
(VEV) as Annex II points 11 to 13 define it for Category 2 PRIIPs: daily log
returns over the five years to each fund's KID date, moments as in point 12
(population standard deviation, skew, excess kurtosis), Cornish-Fisher VaR
at 97.5% over the recommended holding period, then VEV. Our assumptions:
the number of periods per year is how many prices the fund published per
year in that window, and the holding period is read from the KID text.

| | Funds where class = KID SRI |
|---|---|
| Weekly volatility (our main measure) | 66 of 73 |
| VEV (regulation's formula) | 67 of 73 |

| Fund | KID SRI | Weekly vol. | VEV | VEV class |
|---|---|---|---|---|
| ZB Adaptive Balanced | 3 | 4.90% | 4.95% | 2 |
| ZB World Brands Select | 4 | 8.25% | 8.07% | 3 |
| Erste MULTI ASSET | 2 | 5.23% | 4.37% | **2** |
| Eurizon HR Equity World fond | 4 | 11.28% | 10.60% | 3 |
| Eurizon MS 20 | 2 | 5.25% | 3.80% | **2** |
| Eurizon Flexible Equity Strategy | 4 | 7.12% | 7.10% | 3 |
| Eurizon Equity China A | 5 | 18.94% | 20.06% | **5** |

What this shows:

- The regulation's method reproduces the official class for funds 3, 5 and
  7, confirming that their gaps came from the measurement method (daily
  prices) rather than from the funds behaving differently.
- The Cornish-Fisher correction itself is tiny for every fund. Its skew and
  kurtosis terms are divided by the square root of the number of daily
  periods in the holding period and by that number (hundreds to thousands),
  so over holding periods of years the VEV is almost equal to plain daily
  volatility. Our hypothesis that fat tails lift funds 2 and 4 to SRI 4 is
  rejected.
- Fund 1 stays just below 5% (4.95%), still a borderline case.
- Two funds that matched on weekly volatility do not match on VEV: ZB CEE
  Equity (KID 4, VEV 11.5%) and Eurizon HR Flexible 30 fond (KID 3, VEV
  4.6%). Both are within one percentage point of a band boundary.

So even the regulation's formula on the fund's own prices leaves 6 of 73
funds one class away from the KID, all with the KID class higher. Those
cases need information beyond prices (manufacturer decisions under point
52a, the flexible-fund rule in point 14, or different data windows).
