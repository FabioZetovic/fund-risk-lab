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
