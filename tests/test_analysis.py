import pandas as pd
import pytest

from fund_risk_lab.analysis import eligible, fund_table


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
