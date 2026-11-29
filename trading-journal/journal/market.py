import pandas as pd
import yfinance as yf


def ticker_exists(ticker):
    try:
        hist = yf.Ticker(ticker).history(period="5d")
        return not hist.empty
    except Exception:
        return None


def get_history(ticker, start, end=None, pad_days=10):
    start = pd.to_datetime(start) - pd.Timedelta(days=pad_days)
    end = (pd.to_datetime(end) if end is not None else pd.Timestamp.today()) \
        + pd.Timedelta(days=pad_days)
    return yf.Ticker(ticker).history(start=start, end=end)


def get_last_price(ticker):
    hist = yf.Ticker(ticker).history(period="5d")
    return float(hist["Close"].iloc[-1]) if not hist.empty else None
