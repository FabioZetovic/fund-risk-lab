"""Risk metrics computed from weekly returns."""

import numpy as np
import pandas as pd

WEEKS_PER_YEAR = 52


def annualised_volatility(returns: pd.Series, periods_per_year: int = WEEKS_PER_YEAR) -> float:
    """Sample standard deviation of returns scaled to one year.

    Uses ddof=1 (divide by n - 1) because the returns are a sample of the
    fund's behaviour, not the whole population. Needs at least two returns,
    otherwise returns NaN.
    """
    if len(returns) < 2:
        return float("nan")
    return float(returns.std(ddof=1) * np.sqrt(periods_per_year))


def volatility_by_fund(weekly: pd.DataFrame) -> pd.DataFrame:
    """One row per fund: number of weekly returns and annualised volatility.

    n_returns is kept next to the number so a reader can see how much data
    each estimate rests on.
    """
    grouped = weekly.groupby("fund_id")["weekly_return"]
    result = pd.DataFrame(
        {
            "n_returns": grouped.size(),
            "volatility": grouped.apply(annualised_volatility),
        }
    )
    return result.reset_index()


def max_drawdown(values: pd.Series) -> dict:
    """Largest peak-to-trough fall of a price series, as a negative fraction.

    values: prices indexed by date, sorted, only real observations.
    Returns a dict with max_drawdown (e.g. -0.25 for a 25% fall), the peak and
    trough dates, and recovery_date: the first date the price got back to the
    peak (NaT if it never did within the data).
    """
    result = {
        "max_drawdown": float("nan"),
        "peak_date": pd.NaT,
        "trough_date": pd.NaT,
        "recovery_date": pd.NaT,
    }
    if values.empty:
        return result

    running_peak = values.cummax()  # highest price seen so far, at each date
    drawdown = values / running_peak - 1  # how far below that peak we are now (<= 0)
    worst = float(drawdown.min())
    result["max_drawdown"] = worst

    if worst == 0:  # never fell below an earlier peak: no peak/trough to report
        return result

    trough_date = drawdown.idxmin()
    peak_date = values.loc[:trough_date].idxmax()
    after_trough = values.loc[trough_date:]
    recovered = after_trough[after_trough >= values.loc[peak_date]]

    result["peak_date"] = peak_date
    result["trough_date"] = trough_date
    if not recovered.empty:
        result["recovery_date"] = recovered.index[0]
    return result


def drawdown_by_fund(prices: pd.DataFrame) -> pd.DataFrame:
    """max_drawdown for every fund in the long prices table (fund_id, date, value)."""
    rows = []
    for fund_id, group in prices.sort_values(["fund_id", "date"]).groupby("fund_id"):
        row = max_drawdown(group.set_index("date")["value"])
        rows.append({"fund_id": fund_id, **row})
    return pd.DataFrame(rows)


def historical_var(returns: pd.Series, level: float = 0.95, min_returns: int = 20) -> float:
    """Historical Value at Risk: the return that was beaten only in the worst (1 - level) of periods.

    With level=0.95 on monthly returns this answers: "in 95% of past months the
    fund did better than this". Returned as a return (negative = loss),
    e.g. -0.04 means a 4% monthly loss.

    The quantile uses interpolation="lower": it always picks a return that
    actually happened, never a value between two observations, and it is the
    more cautious choice of the two neighbours.

    With fewer than min_returns observations the tail is just one or two
    months, so the function returns NaN instead of a number that looks
    precise but is not.
    """
    if len(returns) < min_returns:
        return float("nan")
    return float(returns.quantile(1 - level, interpolation="lower"))


def var_by_fund(monthly: pd.DataFrame, level: float = 0.95, min_returns: int = 20) -> pd.DataFrame:
    """One row per fund: number of monthly returns and historical VaR."""
    grouped = monthly.groupby("fund_id")["monthly_return"]
    result = pd.DataFrame(
        {
            "n_returns": grouped.size(),
            "var": grouped.apply(historical_var, level=level, min_returns=min_returns),
        }
    )
    return result.reset_index()


# Upper bounds of MRM classes 1-6 (class 7 is everything from 80% up).
# Source: Commission Delegated Regulation (EU) 2017/653, Annex II, point 2,
# consolidated text 02017R0653-20230101.
MRM_UPPER_BOUNDS = [0.005, 0.05, 0.12, 0.20, 0.30, 0.80]


def mrm_class(volatility: float) -> float:
    """Map an annualised volatility to the market risk class 1-7.

    Each class includes its lower bound and excludes its upper bound,
    e.g. exactly 5% is class 3, not class 2. NaN in gives NaN out.
    """
    if pd.isna(volatility):
        return float("nan")
    for risk_class, upper in enumerate(MRM_UPPER_BOUNDS, start=1):
        if volatility < upper:
            return risk_class
    return 7


# ---------- VaR-equivalent volatility (VEV), PRIIPs Category 2 ----------
# Delegated Regulation (EU) 2017/653, Annex II, points 11 to 13
# (consolidated text 02017R0653-20230101).


def return_moments(log_returns: pd.Series) -> dict:
    """Volatility, skew and excess kurtosis exactly as Annex II point 12 defines them.

    Note: the regulation divides by the number of observations M0 (not M0 - 1),
    so sigma here is the population standard deviation.
    """
    r = log_returns.to_numpy(dtype=float)
    m0 = len(r)
    m1 = r.mean()
    m2 = ((r - m1) ** 2).sum() / m0
    m3 = ((r - m1) ** 3).sum() / m0
    m4 = ((r - m1) ** 4).sum() / m0
    sigma = np.sqrt(m2)
    return {
        "n": m0,
        "sigma": float(sigma),
        "skew": float(m3 / sigma**3),
        "excess_kurtosis": float(m4 / sigma**4 - 3),
    }


def cornish_fisher_var(sigma: float, skew: float, excess_kurtosis: float, n_periods: float) -> float:
    """VaR in return space at 97.5% over the holding period (Annex II point 12).

    n_periods: number of return periods in the recommended holding period.
    Skew and fat tails move the 97.5% point away from the normal -1.96.
    """
    sqrt_n = np.sqrt(n_periods)
    z = (
        -1.96
        + 0.474 * skew / sqrt_n
        - 0.0687 * excess_kurtosis / n_periods
        + 0.146 * skew**2 / n_periods
    )
    return float(sigma * sqrt_n * z - 0.5 * sigma**2 * n_periods)


def vev_from_var(var: float, years: float) -> float:
    """VaR-equivalent volatility (Annex II point 13): the annual volatility that
    would give the same 97.5% VaR over `years` if returns were normal."""
    return float((np.sqrt(3.842 - 2 * var) - 1.96) / np.sqrt(years))
