"""Write the per-fund risk table to an Excel file: output/fund_risk_table.xlsx.

Run with:  uv run python scripts/export_excel.py
"""

from pathlib import Path

import pandas as pd

from fund_risk_lab.analysis import eligible, fund_table
from fund_risk_lab.data import (
    PROJECT_ROOT,
    apply_exclusions,
    build_funds,
    build_prices,
    latest_snapshot,
    load_exclusions,
    load_raw,
)

OUT = PROJECT_ROOT / "output" / "fund_risk_table.xlsx"

# Fractions (0.052) are shown as percentages (5.2) in Excel, which is easier to read.
PERCENT_COLUMNS = ["volatility", "worst_week", "max_drawdown", "var"]


def readable(table: pd.DataFrame) -> pd.DataFrame:
    out = table.copy()
    for column in PERCENT_COLUMNS:
        out[column] = (out[column] * 100).round(2)
    out = out.rename(columns={column: f"{column}_pct" for column in PERCENT_COLUMNS})
    # Show dates without a time part (2025-04-09, not 2025-04-09 00:00:00).
    for column in out.select_dtypes("datetime").columns:
        out[column] = out[column].dt.date
    return out


def main() -> None:
    snapshot = latest_snapshot()
    raw = load_raw(snapshot)
    prices = apply_exclusions(build_prices(raw), load_exclusions())
    table = fund_table(build_funds(raw), prices)
    analysed = eligible(table)
    mismatches = analysed[analysed["class_gap"] != 0]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    # One Excel file, three sheets (tabs at the bottom in Excel).
    with pd.ExcelWriter(OUT) as writer:
        readable(analysed).to_excel(writer, sheet_name="analysed", index=False)
        readable(mismatches).to_excel(writer, sheet_name="mismatches", index=False)
        readable(table).to_excel(writer, sheet_name="all_funds", index=False)

    print(f"Snapshot: {snapshot.name}")
    print(f"Wrote {OUT.relative_to(PROJECT_ROOT)}")
    print(f"  analysed:   {len(analysed)} funds")
    print(f"  mismatches: {len(mismatches)} funds")
    print(f"  all_funds:  {len(table)} funds")


if __name__ == "__main__":
    main()
