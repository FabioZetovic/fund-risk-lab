import math

import pandas as pd
import pytest

from fund_risk_lab.analysis import (
    eligible,
    fund_table,
    parse_holding_period,
    vev_by_fund,
    window_stats,
)


def make_funds():
    return pd.DataFrame(
        {
            "fund_id": ["calm", "wild"],
            "name": ["Calm", "Wild"],
            "type": ["bond", "equity"],
            "status": ["open", "closed"],
            "risk": [2, 4],
            "risk_source": ["PRIIPs KID", "PRIIPs KID"],
            "risk_date": pd.to_datetime(["2026-01-01", "2026-01-01"]),
        }
    )


def make_prices():
    """Weekly Friday prices for 30 weeks: 'calm' never moves, 'wild' alternates +-10 %."""
    dates = pd.date_range("2024-01-05", periods=30, freq="7D")
    rows = []
    wild = 100.0
    for i, d in enumerate(dates):
        rows.append(("calm", d, 100.0))
        rows.append(("wild", d, wild))
        wild = wild * 1.10 if i % 2 == 0 else wild / 1.10
    return pd.DataFrame(rows, columns=["fund_id", "date", "value"])


def test_fund_table_one_row_per_fund():
    table = fund_table(make_funds(), make_prices())
    assert list(table["fund_id"]) == ["calm", "wild"]
    assert list(table["n_prices"]) == [30, 30]
    assert list(table["n_weekly"]) == [29, 29]


def test_fund_table_realized_class_and_gap():
    table = fund_table(make_funds(), make_prices()).set_index("fund_id")
    # calm: zero volatility -> class 1; KID says 2 -> gap +1
    assert table.loc["calm", "realized_class"] == 1
    assert table.loc["calm", "class_gap"] == 1
    # wild: returns alternate +10 % and -9.09 % -> weekly std ~9.7 %,
    # x sqrt(52) ~ 70 % a year -> class 6 (30 % to 80 %); KID 4 -> gap -2
    assert table.loc["wild", "volatility"] == pytest.approx(0.70, abs=0.01)
    assert table.loc["wild", "realized_class"] == 6
    assert table.loc["wild", "class_gap"] == -2


def test_eligible_keeps_open_funds_with_enough_history():
    table = fund_table(make_funds(), make_prices())
    assert list(eligible(table, min_prices=30)["fund_id"]) == ["calm"]  # wild is closed
    assert eligible(table, min_prices=31).empty  # not enough history


def test_fund_table_keeps_fund_without_prices():
    funds = make_funds()
    prices = make_prices()
    prices = prices[prices["fund_id"] == "calm"]
    table = fund_table(funds, prices).set_index("fund_id")
    assert pd.isna(table.loc["wild", "volatility"])
    assert pd.isna(table.loc["wild", "realized_class"])


def test_fund_table_worst_week_and_drawdown_dates():
    table = fund_table(make_funds(), make_prices()).set_index("fund_id")
    assert table.loc["calm", "worst_week"] == 0
    # wild's worst week is the fall back from 110 to 100: 100 / 110 - 1
    assert table.loc["wild", "worst_week"] == pytest.approx(100 / 110 - 1)
    assert pd.notna(table.loc["wild", "trough_date"])


# ---------- window stats (e.g. the year 2022) ----------


def prices_from(rows):
    df = pd.DataFrame(rows, columns=["fund_id", "date", "value"])
    df["date"] = pd.to_datetime(df["date"])
    df["value"] = df["value"].astype(float)
    return df


def test_window_return_uses_last_price_before_start():
    prices = prices_from(
        [
            ("a", "2021-12-15", 90),
            ("a", "2021-12-31", 100),  # last price of 2021 = start
            ("a", "2022-06-30", 80),
            ("a", "2022-12-30", 90),  # last price of 2022 = end
            ("a", "2023-01-05", 200),  # after the window: ignored
        ]
    )
    result = window_stats(prices, "2022-01-01", "2022-12-31").set_index("fund_id")
    assert result.loc["a", "window_return"] == pytest.approx(-0.10)
    assert result.loc["a", "window_drawdown"] == pytest.approx(-0.20)
    assert result.loc["a", "window_trough"] == pd.Timestamp("2022-06-30")


def test_fund_starting_inside_window_is_skipped():
    prices = prices_from(
        [
            ("old", "2021-12-31", 100),
            ("old", "2022-12-30", 95),
            ("new", "2022-03-01", 100),  # no price before 2022
            ("new", "2022-12-30", 50),
        ]
    )
    result = window_stats(prices, "2022-01-01", "2022-12-31")
    assert list(result["fund_id"]) == ["old"]


def test_drawdown_counts_fall_from_starting_price():
    # Highest price is the starting one: a steady fall all year
    prices = prices_from(
        [("a", "2021-12-31", 100), ("a", "2022-05-31", 95), ("a", "2022-12-30", 90)]
    )
    result = window_stats(prices, "2022-01-01", "2022-12-31").set_index("fund_id")
    assert result.loc["a", "window_drawdown"] == pytest.approx(-0.10)


# ---------- holding period and VEV per fund ----------


@pytest.mark.parametrize(
    "text, years",
    [
        ("5 godina", 5),
        ("četiri (4) godine", 4),
        ("6 mjeseci", 0.5),
        ("1,15 godina", 1.15),
        ("25 mjeseci", 25 / 12),
        ("1 mjesec ", 1 / 12),
    ],
)
def test_parse_holding_period(text, years):
    assert parse_holding_period(text) == pytest.approx(years)


def test_parse_holding_period_without_number():
    assert math.isnan(parse_holding_period("do dospijeća pod-Fonda "))


def test_vev_by_fund_needs_two_years_of_data():
    funds = make_funds().assign(horizon=["3 godine", "3 godine"])
    prices = make_prices()  # only 30 weeks
    result = vev_by_fund(funds, prices)
    assert result["vev"].isna().all()
