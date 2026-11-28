import copy

import pandas as pd
import pytest

from fund_risk_lab.data import (
    RAW_DIR,
    apply_exclusions,
    build_funds,
    build_prices,
    latest_snapshot,
    load_exclusions,
    load_raw,
)


def make_fund(fund_id, history, risk_date="2026-01-01"):
    """A minimal fake fund with only the fields the loader reads."""
    fund = {
        "id": fund_id,
        "name": f"Fund {fund_id}",
        "isin": "HR0000000001",
        "provider": "test",
        "manager": "Test d.o.o.",
        "bankIds": ["bank-a", "bank-b"],
        "type": "bond",
        "risk": 2,
        "riskSource": "PRIIPs KID",
        "availability": {"status": "open"},
        "inception": "2020-01-01",
        "historyStart": history[0]["date"],
        "horizon": "3 godine",
        "distributionNote": "",
        "history": history,
    }
    if risk_date is not None:
        fund["riskDate"] = risk_date
    return fund


@pytest.fixture
def raw():
    """Two fake funds. Both share one ISIN, like the Eurizon share classes."""
    return {
        "funds": [
            make_fund(
                "b",
                [{"date": "2024-01-03", "value": 10}, {"date": "2024-01-02", "value": 9.5}],
            ),
            make_fund("a", [{"date": "2024-01-02", "value": 100.0}], risk_date=None),
        ]
    }


# ---------- funds ----------


def test_funds_has_one_row_per_fund(raw):
    funds = build_funds(raw)
    assert len(funds) == 2
    assert list(funds["fund_id"]) == ["b", "a"]


def test_funds_flattens_nested_fields(raw):
    funds = build_funds(raw)
    assert list(funds["status"]) == ["open", "open"]
    assert funds.loc[0, "banks"] == "bank-a,bank-b"


def test_funds_missing_risk_date_becomes_nat(raw):
    funds = build_funds(raw)
    assert pd.isna(funds.loc[1, "risk_date"])
    assert funds.loc[0, "risk_date"] == pd.Timestamp("2026-01-01")


def test_funds_rejects_duplicate_fund_id(raw):
    raw["funds"].append(copy.deepcopy(raw["funds"][0]))
    with pytest.raises(ValueError, match="unique"):
        build_funds(raw)


# ---------- prices ----------


def test_prices_is_long_table_with_one_row_per_price(raw):
    prices = build_prices(raw)
    assert list(prices.columns) == ["fund_id", "date", "value"]
    assert len(prices) == 3


def test_prices_sorted_by_fund_then_date(raw):
    prices = build_prices(raw)
    assert list(prices["fund_id"]) == ["a", "b", "b"]
    assert list(prices["value"]) == [100.0, 9.5, 10.0]


def test_prices_values_are_float(raw):
    prices = build_prices(raw)
    assert prices["value"].dtype == "float64"


@pytest.mark.parametrize("bad_value", [0, -1.5])
def test_prices_rejects_non_positive_value(raw, bad_value):
    raw["funds"][0]["history"][0]["value"] = bad_value
    with pytest.raises(ValueError, match="positive"):
        build_prices(raw)


def test_prices_rejects_missing_value(raw):
    raw["funds"][0]["history"][0]["value"] = None
    with pytest.raises(ValueError, match="missing"):
        build_prices(raw)


def test_prices_rejects_duplicate_date(raw):
    raw["funds"][1]["history"].append({"date": "2024-01-02", "value": 101.0})
    with pytest.raises(ValueError, match="same date"):
        build_prices(raw)


# ---------- real snapshot ----------

has_snapshot = any(RAW_DIR.glob("funds_*.json"))


@pytest.mark.skipif(not has_snapshot, reason="no snapshot in data/raw")
def test_real_snapshot_sanity():
    raw = load_raw(latest_snapshot())
    funds = build_funds(raw)
    prices = build_prices(raw)

    assert len(funds) == 116
    assert (funds["status"] == "open").sum() == 91
    assert set(funds["fund_id"]) == set(prices["fund_id"])
    assert (prices["value"] > 0).all()


# ---------- exclusions ----------


def make_exclusions(rows):
    exclusions = pd.DataFrame(rows, columns=["fund_id", "date", "reason"])
    exclusions["date"] = pd.to_datetime(exclusions["date"])
    return exclusions


def test_apply_exclusions_drops_only_listed_price(raw):
    prices = build_prices(raw)
    exclusions = make_exclusions([("b", "2024-01-02", "test")])
    kept = apply_exclusions(prices, exclusions)
    assert len(kept) == 2
    assert list(zip(kept["fund_id"], kept["date"].dt.strftime("%Y-%m-%d"))) == [
        ("a", "2024-01-02"),
        ("b", "2024-01-03"),
    ]


def test_apply_exclusions_fails_on_unknown_row(raw):
    prices = build_prices(raw)
    exclusions = make_exclusions([("b", "2030-01-01", "typo in date")])
    with pytest.raises(ValueError, match="not found"):
        apply_exclusions(prices, exclusions)


@pytest.mark.skipif(not has_snapshot, reason="no snapshot in data/raw")
def test_real_exclusions_all_match_snapshot():
    prices = build_prices(load_raw(latest_snapshot()))
    exclusions = load_exclusions()
    kept = apply_exclusions(prices, exclusions)
    assert len(prices) - len(kept) == len(exclusions)
