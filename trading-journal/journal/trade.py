from datetime import date, datetime
import re

import pandas as pd

CONTRACT_MULTIPLIER = 100
_TICKER_RE = re.compile(r"^[A-Z0-9.\-^=]{1,12}$")


class ValidationError(ValueError):
    pass


def _parse_date(value, label="Date"):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(str(value).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError(f"{label} must be in YYYY-MM-DD format.")



'''
This function basically validates the trade details which includes, tickers, quanitity, prices, and date.
This function also checks for extra requirements for options, such as call/put type, and strike price, 
expiration date, and the number of contract quantities.

'''

def validate_trade(ticker, quantity, entry_price, exit_price, trade_date=None,
                   notes="", asset_type="stock", option_type="", strike=None,
                   expiration=None):
    asset_type = str(asset_type).strip().lower()
    if asset_type not in ("stock", "option"):
        raise ValidationError("Asset type must be 'stock' or 'option'.")

    ticker = str(ticker).strip().upper()
    if not _TICKER_RE.match(ticker):
        raise ValidationError(f"Invalid ticker symbol: {ticker!r}")

    try:
        quantity = float(quantity)
        entry_price = float(entry_price)
        exit_price = float(exit_price)
    except (TypeError, ValueError):
        raise ValidationError("Quantity, entry price and exit price must be numbers.")

    if quantity <= 0:
        raise ValidationError("Quantity must be greater than 0.")
    if entry_price <= 0 or exit_price <= 0:
        raise ValidationError("Prices must be greater than 0.")

    trade_date = date.today() if trade_date in (None, "") else _parse_date(trade_date)
    if trade_date > date.today():
        raise ValidationError("Trade date cannot be in the future.")

    opt_type, opt_strike, opt_exp = "", None, None
    if asset_type == "option":
        opt_type = str(option_type).strip().lower()
        if opt_type not in ("call", "put"):
            raise ValidationError("Option type must be 'call' or 'put'.")
        try:
            opt_strike = float(strike)
        except (TypeError, ValueError):
            raise ValidationError("Strike price must be a number.")
        if opt_strike <= 0:
            raise ValidationError("Strike price must be greater than 0.")
        if expiration in (None, ""):
            raise ValidationError("Options need an expiration date.")
        exp = _parse_date(expiration, "Expiration")
        if exp < trade_date:
            raise ValidationError("Expiration cannot be before the trade date.")
        opt_exp = exp.isoformat()
        if quantity != int(quantity):
            raise ValidationError("Contracts must be a whole number.")

    return {
        "date": trade_date.isoformat(),
        "asset_type": asset_type,
        "ticker": ticker,
        "option_type": opt_type,
        "strike": opt_strike,
        "expiration": opt_exp,
        "quantity": quantity,
        "entry_price": entry_price,
        "exit_price": exit_price,
        "notes": str(notes).strip(),
    }


# This Function calculates the P & L of every trade the user puts in
def calculate_pnl(quantity, entry_price, exit_price, asset_type="stock"):
    multiplier = CONTRACT_MULTIPLIER if asset_type == "option" else 1
    pnl = (exit_price - entry_price) * quantity * multiplier
    pct = (exit_price - entry_price) / entry_price * 100
    return round(pnl, 2), round(pct, 2)


def build_trade(**kwargs):
    trade = validate_trade(**kwargs)
    trade["pnl"], trade["pct_change"] = calculate_pnl(
        trade["quantity"], trade["entry_price"], trade["exit_price"], trade["asset_type"]
    )
    return trade


"""
Creates a readable label for each trade based on its asset type.
For options, includes the strike price, call/put type, and expiration date.
"""
def contract_label(row):
    if str(row.get("asset_type", "stock")).lower() != "option":
        return str(row["ticker"])

    kind = "C" if str(row["option_type"]).lower() == "call" else "P"
    expiration = pd.to_datetime(row["expiration"], errors="coerce")

    if pd.notna(expiration):
        return f"{row['ticker']} {float(row['strike']):g}{kind} {expiration:%m/%d}"

    return f"{row['ticker']} {float(row['strike']):g}{kind}"