import pandas as pd

from journal import analytics, charts, market, storage
from journal.trade import ValidationError, build_trade, contract_label


def add_trade():
    print("\n--- Add new trade ---")
    is_option = input("Stock or option? (s/o): ").strip().lower().startswith("o")
    ticker = input("Ticker (underlying for options): ").strip().upper()
    if market.ticker_exists(ticker) is False:
        print(f"Yahoo Finance couldn't find '{ticker}'. Check the symbol and try again.")
        return

    extra = {"asset_type": "stock"}
    if is_option:
        kind = input("Call or put? (c/p): ").strip().lower()
        extra = {
            "asset_type": "option",
            "option_type": {"c": "call", "p": "put"}.get(kind, kind),
            "strike": input("Strike price: "),
            "expiration": input("Expiration (YYYY-MM-DD): "),
        }
    unit = "Contracts" if is_option else "Shares"
    price_note = " (per share of premium)" if is_option else ""
    try:
        trade = build_trade(
            ticker=ticker,
            quantity=input(f"{unit}: "),
            entry_price=input(f"Entry price{price_note}: "),
            exit_price=input(f"Exit price{price_note}: "),
            trade_date=input("Trade date (YYYY-MM-DD, blank = today): "),
            notes=input("Notes: "),
            **extra,
        )
    except ValidationError as e:
        print(f"Invalid input: {e}")
        return

    storage.append_trade(trade)
    print(f"Saved! P&L: ${trade['pnl']:,.2f} ({trade['pct_change']:+.2f}%)")
    performance_summary()


def check_history():
    df = storage.load_trades()
    if df.empty:
        print("\nNo trades yet. Add one first.")
        return
    print("\n--- Trade history ---")
    view = df.assign(
        date=df["date"].dt.strftime("%Y-%m-%d"),
        contract=df.apply(contract_label, axis=1),
    )[["date", "contract", "quantity", "entry_price", "exit_price", "pnl", "pct_change", "notes"]]
    with pd.option_context("display.max_rows", None, "display.width", 160):
        print(view.to_string())
    performance_summary(df)


def performance_summary(df=None):
    df = storage.load_trades() if df is None else df
    if df.empty:
        print("No trades yet.")
        return
    analytics.print_summary(analytics.summarize(df))
    if input("\nShow charts? (y/n): ").strip().lower() == "y":
        charts.all_charts(df)


def view_trade_chart():
    df = storage.load_trades()
    if df.empty:
        print("No trades yet.")
        return
    idx = input("Trade row number (see history): ").strip()
    if not idx.isdigit() or int(idx) >= len(df):
        print("Invalid row number.")
        return
    trade = df.iloc[int(idx)].to_dict()
    hist = market.get_history(trade["ticker"], trade["date"])
    if hist.empty:
        print("Couldn't download price history.")
        return
    charts.trade_price_chart(trade, hist)


def view_calendar():
    df = storage.load_trades()
    if df.empty:
        print("No trades yet.")
        return
    raw = input("Month (YYYY-MM, blank = latest trade month): ").strip()
    year = month = None
    if raw:
        try:
            ts = pd.to_datetime(raw + "-01")
            year, month = ts.year, ts.month
        except ValueError:
            print("Use the format YYYY-MM, e.g. 2026-11.")
            return
    charts.calendar_chart(df, year, month)


MENU = {"1": ("Add new trade (stock or option)", add_trade),
        "2": ("Check trade history", check_history),
        "3": ("Performance summary", performance_summary),
        "4": ("Price chart for a trade (Yahoo Finance)", view_trade_chart),
        "5": ("Daily P&L calendar", view_calendar),
        "6": ("Quit", None)}


def main():
    print("=== Stock Trading Journal ===")
    while True:
        print()
        for k, (label, _) in MENU.items():
            print(f"{k}. {label}")
        choice = input("Choose: ").strip()
        if choice not in MENU:
            print(f"Please pick 1-{len(MENU)}.")
        elif MENU[choice][1] is None:
            break
        else:
            MENU[choice][1]()


if __name__ == "__main__":
    main()
