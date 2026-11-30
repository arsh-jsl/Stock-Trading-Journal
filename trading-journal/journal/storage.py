
from pathlib import Path
import pandas as pd

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "trades.csv"

COLUMNS = [
    "date", "asset_type", "ticker", "option_type", "strike", "expiration",
    "quantity", "entry_price", "exit_price", "pnl", "pct_change", "notes"
]


# Loads trades from the CSV file
def load_trades(path=DATA_FILE):
    path = Path(path)

    if not path.exists():
        return pd.DataFrame(columns=COLUMNS)

    df = pd.read_csv(path)

    defaults = {
        "asset_type": "stock",
        "option_type": "",
        "strike": None,
        "expiration": None,
        "notes": ""
    }

    for col, value in defaults.items():
        if col not in df.columns:
            df[col] = value

    df["date"] = pd.to_datetime(df["date"])
    df["expiration"] = pd.to_datetime(df["expiration"], errors="coerce")
    df["strike"] = pd.to_numeric(df["strike"], errors="coerce")

    df = df.fillna({"asset_type": "stock", "option_type": "", "notes": ""})

    return df[COLUMNS].sort_values("date").reset_index(drop=True)


# Saves trades to the CSV file
def save_trades(df, path=DATA_FILE):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    df["expiration"] = pd.to_datetime(df["expiration"], errors="coerce").dt.strftime("%Y-%m-%d")

    df[COLUMNS].to_csv(path, index=False)


# Adds a new trade and saves the updated list
def append_trade(trade, path=DATA_FILE):
    df = load_trades(path)
    df = pd.concat([df, pd.DataFrame([trade])], ignore_index=True)
    save_trades(df, path)

    return load_trades(path)
