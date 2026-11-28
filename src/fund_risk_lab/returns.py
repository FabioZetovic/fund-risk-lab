"""Turn the long prices table into weekly or monthly returns."""

import pandas as pd

# pandas period codes: weeks run Monday to Sunday, months are calendar months.
WEEKLY = "W-SUN"
MONTHLY = "M"


def period_prices(prices: pd.DataFrame, freq: str, label: str) -> pd.DataFrame:
    """Last real price of each fund in each period (week or month).

    Periods without any price simply do not appear. Nothing is filled.
    `label` names the output column holding the period's last calendar day.
    """
    df = prices.sort_values(["fund_id", "date"]).copy()
    # Each row gets the period it falls in, e.g. Wed 2024-01-03 -> week 2024-01-01/2024-01-07.
    df["period"] = df["date"].dt.to_period(freq)
    # Rows are sorted by date, so tail(1) keeps the last real price in each (fund, period).
    last = df.groupby(["fund_id", "period"]).tail(1).copy()
    last[label] = last["period"].dt.end_time.dt.normalize()
    return last[["fund_id", "period", label, "date", "value"]].reset_index(drop=True)


def period_returns(prices: pd.DataFrame, freq: str, label: str, column: str) -> pd.DataFrame:
    """Simple returns per fund between consecutive periods: value / previous value - 1.

    A return is kept only when the previous period also has a price. If a
    period is missing, the return across the gap would cover two or more
    periods, so it is dropped instead of being treated as a one-period return.
    """
    df = period_prices(prices, freq, label)

    # shift(1) inside each fund: the previous row of the same fund, never of another fund.
    by_fund = df.groupby("fund_id")
    prev_value = by_fund["value"].shift(1)
    prev_period = by_fund["period"].shift(1)

    df[column] = df["value"] / prev_value - 1
    # Period + 1 is the next week/month, so this is True only for back-to-back periods.
    consecutive = df["period"] == prev_period + 1

    result = df[consecutive]
    return result[["fund_id", label, "date", column]].reset_index(drop=True)


def weekly_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Last real price of each fund in each Monday-to-Sunday week."""
    return period_prices(prices, WEEKLY, "week_end").drop(columns="period")


def weekly_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Week-on-week returns; returns across a missing week are dropped."""
    return period_returns(prices, WEEKLY, "week_end", "weekly_return")


def monthly_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Month-on-month returns; returns across a missing month are dropped."""
    return period_returns(prices, MONTHLY, "month_end", "monthly_return")
