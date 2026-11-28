import pandas as pd
import pytest

from fund_risk_lab.returns import monthly_returns, weekly_prices, weekly_returns


def make_prices(rows):
    """rows: list of (fund_id, 'YYYY-MM-DD', value)."""
    prices = pd.DataFrame(rows, columns=["fund_id", "date", "value"])
    prices["date"] = pd.to_datetime(prices["date"])
    prices["value"] = prices["value"].astype(float)
    return prices


# 2024-01-01 is a Monday, so weeks are:
#   week 1: Mon 01-01 .. Sun 01-07
#   week 2: Mon 01-08 .. Sun 01-14
#   week 3: Mon 01-15 .. Sun 01-21
#   week 4: Mon 01-22 .. Sun 01-28


def test_weekly_prices_takes_last_real_price_in_week():
    prices = make_prices([("a", "2024-01-01", 100), ("a", "2024-01-03", 110)])
    weekly = weekly_prices(prices)
    assert len(weekly) == 1
    assert weekly.loc[0, "value"] == 110
    assert weekly.loc[0, "date"] == pd.Timestamp("2024-01-03")
    assert weekly.loc[0, "week_end"] == pd.Timestamp("2024-01-07")


def test_sunday_belongs_to_the_week_it_ends():
    prices = make_prices([("a", "2024-01-05", 100), ("a", "2024-01-07", 105)])
    weekly = weekly_prices(prices)
    assert len(weekly) == 1
    assert weekly.loc[0, "value"] == 105


def test_known_weekly_return():
    prices = make_prices(
        [
            ("a", "2024-01-01", 100),
            ("a", "2024-01-05", 100),  # last in week 1
            ("a", "2024-01-10", 121),  # last in week 2
        ]
    )
    returns = weekly_returns(prices)
    assert len(returns) == 1
    assert returns.loc[0, "weekly_return"] == pytest.approx(0.21)


def test_constant_price_gives_zero_returns():
    days = pd.date_range("2024-01-01", periods=28, freq="D")
    prices = make_prices([("a", d.strftime("%Y-%m-%d"), 50) for d in days])
    returns = weekly_returns(prices)
    assert len(returns) == 3  # 4 weeks of prices -> 3 returns
    assert (returns["weekly_return"] == 0).all()


def test_first_week_has_no_return():
    prices = make_prices([("a", "2024-01-05", 100)])
    assert weekly_returns(prices).empty


def test_return_across_missing_week_is_dropped():
    prices = make_prices(
        [
            ("a", "2024-01-05", 100),  # week 1
            # week 2: no price at all
            ("a", "2024-01-19", 120),  # week 3
            ("a", "2024-01-26", 132),  # week 4
        ]
    )
    returns = weekly_returns(prices)
    # Only week 3 -> week 4 is a real one-week return.
    assert list(returns["week_end"]) == [pd.Timestamp("2024-01-28")]
    assert returns.loc[0, "weekly_return"] == pytest.approx(0.10)


def test_funds_are_never_mixed():
    prices = make_prices(
        [
            ("a", "2024-01-05", 100),
            ("a", "2024-01-12", 110),
            ("b", "2024-01-12", 50),  # b's first week: must not use a's price
            ("b", "2024-01-19", 55),
        ]
    )
    returns = weekly_returns(prices)
    a = returns[returns["fund_id"] == "a"]["weekly_return"]
    b = returns[returns["fund_id"] == "b"]["weekly_return"]
    assert list(a) == pytest.approx([0.10])
    assert list(b) == pytest.approx([0.10])
    assert len(returns) == 2


# ---------- monthly ----------


def test_monthly_returns_use_last_price_in_month():
    prices = make_prices(
        [
            ("a", "2024-01-10", 90),
            ("a", "2024-01-31", 100),  # last in January
            ("a", "2024-02-15", 130),
            ("a", "2024-02-29", 110),  # last in February
        ]
    )
    returns = monthly_returns(prices)
    assert len(returns) == 1
    assert returns.loc[0, "monthly_return"] == pytest.approx(0.10)
    assert returns.loc[0, "month_end"] == pd.Timestamp("2024-02-29")


def test_monthly_return_across_missing_month_is_dropped():
    prices = make_prices(
        [
            ("a", "2024-01-31", 100),
            # February: no price
            ("a", "2024-03-29", 120),
            ("a", "2024-04-30", 126),
        ]
    )
    returns = monthly_returns(prices)
    assert list(returns["month_end"]) == [pd.Timestamp("2024-04-30")]
    assert returns.loc[0, "monthly_return"] == pytest.approx(0.05)
