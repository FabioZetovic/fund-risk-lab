"""Load a BirajFond snapshot into two tidy tables: `funds` and `prices`."""

import json
from pathlib import Path

import pandas as pd

# Project root is three levels up from this file: src/fund_risk_lab/data.py
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def latest_snapshot(raw_dir: Path = RAW_DIR) -> Path:
    """Return the newest funds_<date>.json file in raw_dir."""
    paths = sorted(raw_dir.glob("funds_*.json"))
    if not paths:
        raise FileNotFoundError(f"No funds_*.json snapshot in {raw_dir}")
    # ISO dates (YYYY-MM-DD) sort correctly as plain strings, so the last one is the newest.
    return paths[-1]


def load_raw(path: Path) -> dict:
    """Read a snapshot file exactly as the API returned it."""
    return json.loads(path.read_text(encoding="utf-8"))


def build_funds(raw: dict) -> pd.DataFrame:
    """One row per fund with the metadata we need. Key: fund_id (isin is not unique)."""
    rows = []
    for fund in raw["funds"]:
        rows.append(
            {
                "fund_id": fund["id"],
                "name": fund["name"],
                "isin": fund["isin"],
                "provider": fund["provider"],
                "manager": fund["manager"],
                "banks": ",".join(fund["bankIds"]),
                "type": fund["type"],
                "risk": fund["risk"],
                "risk_source": fund["riskSource"],
                # 3 funds have no riskDate key at all; .get() returns None instead of crashing.
                "risk_date": fund.get("riskDate"),
                "status": fund["availability"]["status"],
                "inception": fund["inception"],
                "history_start": fund["historyStart"],
                "horizon": fund["horizon"],
                "distribution_note": fund["distributionNote"],
            }
        )

    funds = pd.DataFrame(rows)

    # Text dates -> real datetime values, so we can compare and subtract them.
    for column in ["risk_date", "inception", "history_start"]:
        funds[column] = pd.to_datetime(funds[column])

    if not funds["fund_id"].is_unique:
        raise ValueError("fund_id must be unique")
    return funds


def build_prices(raw: dict) -> pd.DataFrame:
    """Long table, one row per real price: fund_id, date, value.

    Only observed prices are kept. Nothing is filled or interpolated.
    """
    rows = []
    for fund in raw["funds"]:
        for point in fund["history"]:
            rows.append(
                {"fund_id": fund["id"], "date": point["date"], "value": point["value"]}
            )

    # columns= keeps the right shape even if rows is empty.
    prices = pd.DataFrame(rows, columns=["fund_id", "date", "value"])
    prices["date"] = pd.to_datetime(prices["date"])
    prices["value"] = prices["value"].astype(float)

    if prices.isna().any().any():
        raise ValueError("prices contain missing values")
    if (prices["value"] <= 0).any():
        raise ValueError("prices must be positive")
    if prices.duplicated(subset=["fund_id", "date"]).any():
        raise ValueError("a fund has two prices on the same date")

    return prices.sort_values(["fund_id", "date"]).reset_index(drop=True)
