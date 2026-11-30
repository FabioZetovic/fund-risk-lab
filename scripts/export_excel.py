"""Write the per-fund risk table to a formatted Excel file: output/fund_risk_table.xlsx.

Run with:  uv run python scripts/export_excel.py
"""

import argparse
from pathlib import Path

import pandas as pd
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from fund_risk_lab.analysis import eligible, fund_table
from fund_risk_lab.data import (
    PROJECT_ROOT,
    REFERENCE_SNAPSHOT,
    apply_exclusions,
    build_funds,
    build_prices,
    latest_snapshot,
    load_exclusions,
    load_raw,
)

OUT = PROJECT_ROOT / "output" / "fund_risk_table.xlsx"

# Which columns go into the file, in this order: data column, readable header,
# what it means (documentation only) and an Excel number format.
COLUMNS = [
    ("name", "Fund", "Fund name", None),
    ("type", "Type", "bond, mixed, equity, money or other", None),
    ("risk", "KID SRI", "Official risk class (1-7) from the fund's KID", "0"),
    ("realized_class", "Measured class", "Class implied by measured volatility, same bands as the regulation", "0"),
    ("class_gap", "Gap", "KID SRI minus measured class; positive = official class is higher", "+0;-0;0"),
    ("volatility", "Volatility", "Annualised volatility from weekly returns", "0.00%"),
    ("worst_week", "Worst week", "Worst single weekly return", "0.00%"),
    ("max_drawdown", "Max drawdown", "Largest fall from a previous peak (daily prices)", "0.00%"),
    ("peak_date", "Peak", "Date of the peak before the largest fall", "yyyy-mm-dd"),
    ("trough_date", "Low", "Date of the low of the largest fall", "yyyy-mm-dd"),
    ("recovery_date", "Recovered", "First date back at the peak (empty = not yet)", "yyyy-mm-dd"),
    ("var", "VaR 95% (monthly)", "Monthly return beaten in 95% of months", "0.00%"),
    ("status", "Status", "open, closed, restricted or unconfirmed", None),
    ("n_prices", "Daily prices", "Number of real daily prices", "#,##0"),
    ("first_date", "First price", "Date of the first price", "yyyy-mm-dd"),
    ("last_date", "Last price", "Date of the last price", "yyyy-mm-dd"),
    ("risk_date", "KID date", "Date of the KID the SRI comes from", "yyyy-mm-dd"),
    ("risk_source", "SRI source", "Where the SRI was taken from", None),
    ("fund_id", "Fund ID", "Unique fund identifier (ISIN where unique)", None),
]

HEADER_FILL = PatternFill("solid", fgColor="DCE8F8")  # light blue: Excel's white filter buttons blend in
HEADER_FONT = Font(bold=True, color="104281")
GAP_FILL = PatternFill("solid", fgColor="FBE3D8")  # light orange: KID class differs
BAND_FILL = PatternFill("solid", fgColor="F4F3F0")  # light grey: every other row
THIN = Side(style="thin", color="D9D8D4")


# The source data is partly in Croatian; the file is in English.
SOURCE_LABELS = {
    "PRIIPs KID — preslika dokumenta upravitelja": "PRIIPs KID (copy of the manager's document)",
    "Službeni podaci UniCredit Investa": "Official UniCredit Invest data",
    "RBA — pregled SRI pokazatelja, studeni 2025.": "RBA overview of SRI values, November 2025",
}


def prepare(table: pd.DataFrame) -> pd.DataFrame:
    """Keep the listed columns, in order, with readable headers and English labels."""
    out = table[[c[0] for c in COLUMNS]].copy()
    out["risk_source"] = out["risk_source"].replace(SOURCE_LABELS)
    # Excel cannot store missing dates (NaT); an empty cell is clearer anyway.
    for column in out.select_dtypes("datetime").columns:
        out[column] = out[column].dt.date.astype(object).where(out[column].notna(), None)
    return out.rename(columns={c[0]: c[1] for c in COLUMNS})


def shown_text(value, fmt: str | None) -> str:
    """Roughly the text Excel displays for a value with this number format."""
    if value is None or value == "":
        return ""
    if fmt == "0.00%" and isinstance(value, (int, float)):
        return f"{value:.2%}"
    if fmt == "yyyy-mm-dd":
        return "2000-01-01"  # dates are always 10 characters
    if fmt == "#,##0" and isinstance(value, (int, float)):
        return f"{value:,.0f}"
    return str(value)


def style_sheet(ws: Worksheet, n_rows: int) -> None:
    """Header colour, column widths, number formats, filters, frozen header, row highlights."""
    n_cols = len(COLUMNS)
    last_col = get_column_letter(n_cols)

    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 24

    for i, (_, header, _, fmt) in enumerate(COLUMNS, start=1):
        letter = get_column_letter(i)
        # Width from what Excel will SHOW, not the raw value (0.0102... shows as 1.02%).
        shown = [len(shown_text(c.value, fmt)) for c in ws[letter][1:]]
        # + 5 for the header: room for its text plus Excel's filter button
        longest = max([len(header) + 5] + shown)
        limit = 80 if i == 1 else 45  # fund names: wide enough to show in full
        ws.column_dimensions[letter].width = min(longest + 3, limit)
        for cell in ws[letter][1:]:
            if fmt:
                cell.number_format = fmt
            cell.border = Border(bottom=THIN)
            if i > 2:
                cell.alignment = Alignment(horizontal="center")

    ws.freeze_panes = "B2"  # header row and fund name stay visible while scrolling
    ws.auto_filter.ref = f"A1:{last_col}{n_rows + 1}"

    if n_rows:
        data_range = f"A2:{last_col}{n_rows + 1}"
        gap_col = get_column_letter([c[0] for c in COLUMNS].index("class_gap") + 1)
        # Rows where the KID class differs from the measured one: light orange.
        ws.conditional_formatting.add(
            data_range,
            FormulaRule(formula=[f'AND(${gap_col}2<>"",${gap_col}2<>0)'], fill=GAP_FILL, stopIfTrue=True),
        )
        # Every other row: light grey, so long rows are easy to follow.
        ws.conditional_formatting.add(data_range, FormulaRule(formula=["MOD(ROW(),2)=0"], fill=BAND_FILL))


def snapshot_from_args() -> Path:
    """--snapshot PATH picks a snapshot; without it, the newest one in data/raw is used."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--snapshot",
        type=Path,
        default=None,
        help=f"snapshot JSON to use (README numbers: {REFERENCE_SNAPSHOT.relative_to(PROJECT_ROOT)})",
    )
    args = parser.parse_args()
    return args.snapshot if args.snapshot is not None else latest_snapshot()


def main() -> None:
    snapshot = snapshot_from_args()
    raw = load_raw(snapshot)
    prices = apply_exclusions(build_prices(raw), load_exclusions())
    table = fund_table(build_funds(raw), prices)
    analysed = eligible(table)
    mismatches = analysed[analysed["class_gap"] != 0]

    sheets = {
        "analysed": analysed.sort_values(["risk", "volatility"]),
        "mismatches": mismatches.sort_values(["risk", "volatility"]),
        "all_funds": table.sort_values(["type", "name"]),
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    try:
        handle = open(OUT, "ab")
    except PermissionError:
        raise SystemExit(f"{OUT.relative_to(PROJECT_ROOT)} is open in Excel. Close it and run again.")
    handle.close()
    # One Excel file, several sheets (tabs at the bottom in Excel).
    with pd.ExcelWriter(OUT, engine="openpyxl") as writer:
        for name, data in sheets.items():
            prepare(data).to_excel(writer, sheet_name=name, index=False)
            style_sheet(writer.sheets[name], len(data))

    print(f"Snapshot: {snapshot.name}")
    print(f"Wrote {OUT.relative_to(PROJECT_ROOT)}")
    print(f"  analysed:   {len(analysed)} funds")
    print(f"  mismatches: {len(mismatches)} funds")
    print(f"  all_funds:  {len(table)} funds")


if __name__ == "__main__":
    main()
