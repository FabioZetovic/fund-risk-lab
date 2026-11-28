"""Turn the long prices table into weekly returns."""

import pandas as pd


def weekly_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Last real price of each fund in each calendar week (Monday to Sunday).

    Weeks without any price simply do not appear. Nothing is filled.
    """
    df = prices.sort_values(["fund_id", "date"]).copy()
    # Label each row with the Sunday that ends its week, e.g. Wed 2024-01-03 -> Sun 2024-01-07.
    df["week_end"] = df["date"].dt.to_period("W-SUN").dt.end_time.dt.normalize()
    # Rows are sorted by date, so tail(1) keeps the last real price in each (fund, week).
    last = df.groupby(["fund_id", "week_end"]).tail(1)
    return last[["fund_id", "week_end", "date", "value"]].reset_index(drop=True)


def weekly_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Simple weekly returns per fund: value / previous week's value - 1.

    A return is kept only when the previous week also has a price.
    If a week is missing, the return across the gap would cover two or more
    weeks, so it is dropped instead of being treated as a one-week return.
    """
    weekly = weekly_prices(prices)

    # shift(1) inside each fund: the previous row of the same fund, never of another fund.
    by_fund = weekly.groupby("fund_id")
    prev_value = by_fund["value"].shift(1)
    prev_week = by_fund["week_end"].shift(1)

    weekly["weekly_return"] = weekly["value"] / prev_value - 1
    consecutive = (weekly["week_end"] - prev_week) == pd.Timedelta(days=7)

    result = weekly[consecutive]
    return result[["fund_id", "week_end", "date", "weekly_return"]].reset_index(drop=True)
