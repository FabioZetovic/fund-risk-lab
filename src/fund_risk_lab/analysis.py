"""Build one table with every fund's official risk class next to its measured risk."""

import pandas as pd

from fund_risk_lab.metrics import (
    drawdown_by_fund,
    max_drawdown,
    mrm_class,
    var_by_fund,
    volatility_by_fund,
)
from fund_risk_lab.returns import monthly_returns, weekly_returns

# Agreed in the project plan: about 3 years of daily prices.
MIN_PRICES = 750


def fund_table(funds: pd.DataFrame, prices: pd.DataFrame) -> pd.DataFrame:
    """One row per fund: KID risk class, measured risk metrics and the class implied by volatility.

    realized_class: the MRM class (1-7) that the fund's weekly volatility falls into.
    class_gap: KID risk class minus realized_class. Positive means the KID class
    is higher than the measured volatility alone would give.
    """
    history = (
        prices.groupby("fund_id")
        .agg(n_prices=("value", "size"), first_date=("date", "min"), last_date=("date", "max"))
        .reset_index()
    )
    weekly = weekly_returns(prices)
    volatility = volatility_by_fund(weekly).rename(columns={"n_returns": "n_weekly"})
    # Worst single week: shows sudden drops that volatility alone averages away.
    worst_week = weekly.groupby("fund_id")["weekly_return"].min().rename("worst_week").reset_index()
    drawdown = drawdown_by_fund(prices)[
        ["fund_id", "max_drawdown", "peak_date", "trough_date", "recovery_date"]
    ]
    var = var_by_fund(monthly_returns(prices)).rename(columns={"n_returns": "n_monthly"})

    columns = ["fund_id", "name", "type", "status", "risk", "risk_source", "risk_date"]
    table = (
        funds[columns]
        .merge(history, on="fund_id", how="left")
        .merge(volatility, on="fund_id", how="left")
        .merge(worst_week, on="fund_id", how="left")
        .merge(drawdown, on="fund_id", how="left")
        .merge(var, on="fund_id", how="left")
    )

    # Int64 (capital I) is pandas' whole-number type that can also hold "missing".
    table["realized_class"] = table["volatility"].map(mrm_class).astype("Int64")
    table["class_gap"] = table["risk"] - table["realized_class"]
    return table


def eligible(table: pd.DataFrame, min_prices: int = MIN_PRICES) -> pd.DataFrame:
    """Funds used in the main analysis: open to new money and with enough price history."""
    keep = (table["status"] == "open") & (table["n_prices"] >= min_prices)
    return table[keep].reset_index(drop=True)


def window_stats(prices: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    """Return and max drawdown of each fund over a calendar window, e.g. the year 2022.

    The starting price is the last real price BEFORE `start` (for 2022: the
    last price of 2021), so a fund only gets a result if it already existed
    before the window. The end price is the last real price on or before `end`.
    The drawdown is measured on prices from that starting price to `end`.
    """
    start_ts, end_ts = pd.Timestamp(start), pd.Timestamp(end)
    rows = []
    for fund_id, group in prices.sort_values(["fund_id", "date"]).groupby("fund_id"):
        before = group[group["date"] < start_ts]
        if before.empty:
            continue  # no real price before the window: not comparable
        start_row = before.iloc[-1]
        inside = group[(group["date"] >= start_row["date"]) & (group["date"] <= end_ts)]
        end_row = inside.iloc[-1]
        drawdown = max_drawdown(inside.set_index("date")["value"])
        rows.append(
            {
                "fund_id": fund_id,
                "start_date": start_row["date"],
                "end_date": end_row["date"],
                "window_return": end_row["value"] / start_row["value"] - 1,
                "window_drawdown": drawdown["max_drawdown"],
                "window_trough": drawdown["trough_date"],
            }
        )
    return pd.DataFrame(
        rows,
        columns=["fund_id", "start_date", "end_date", "window_return", "window_drawdown", "window_trough"],
    )
