# Stock Trading Journal

Log **stock and options** trades, store P&L / % change / notes in CSV, and visualize performance — including a daily P&L calendar.

**Stack:** Python, yfinance (Yahoo Finance), pandas, matplotlib, Jupyter, VS Code, GitHub.

## Setup
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Use
```bash
python main.py                        # terminal menu
jupyter notebook notebooks/           # analysis notebook
pytest                                # run tests
```

## Flow
Dashboard → Add trade (enter → validate → calculate P/L) **or** Check history (load CSV) → Save CSV → Performance summary → Stats + Charts → Display.

## Data
`data/trades.csv` columns: date, asset_type, ticker, option_type, strike, expiration, quantity, entry_price, exit_price, pnl, pct_change, notes.
For options, `quantity` is contracts and P&L = (exit - entry) x contracts x 100.
Copy `data/sample_trades.csv` to `data/trades.csv` to try it with sample data.

## Calendar
Menu option 5 (or `charts.calendar_chart(df)` in the notebook) shows each day's total P&L and trade count, plus weekly totals.
