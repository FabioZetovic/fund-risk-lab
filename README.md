# fund-risk-lab

Does the official risk class (SRI 1–7, from each fund's KID) match how much
Croatian retail funds actually moved?

> Work in progress. The full write-up (question, data, method, findings,
> limitations) comes at the end of the project. Reviewed cases so far are in
> [docs/findings.md](docs/findings.md).

Information only, not investment advice.

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12.

```powershell
uv sync
```

## Usage

Run the tests:

```powershell
uv run pytest
```

Export the per-fund risk table to Excel (`output/fund_risk_table.xlsx`, sheets
`analysed`, `mismatches` and `all_funds`; percentages are plain numbers, so
5.23 means 5.23%):

```powershell
uv run python scripts/export_excel.py
```

Download a fresh data snapshot from the BirajFond API (one request; saved as
`data/raw/funds_<date>.json`, which is not committed):

```powershell
uv run python scripts/explore_api.py
```

## Project layout

| Path | Contents |
|---|---|
| `src/fund_risk_lab/data.py` | load a snapshot into `funds` and `prices` tables; hand-reviewed price exclusions |
| `src/fund_risk_lab/returns.py` | weekly and monthly returns (last real price per period, nothing filled) |
| `src/fund_risk_lab/metrics.py` | volatility, max drawdown, historical VaR, MRM class bands |
| `src/fund_risk_lab/analysis.py` | one row per fund: KID class next to measured risk |
| `data/exclusions.csv` | prices excluded as data errors, each with a reason |
| `docs/findings.md` | funds where the KID class differs from measured volatility |
| `notes/` | study notes (Croatian) |
