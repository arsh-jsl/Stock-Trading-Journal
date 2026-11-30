
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

"""
Creates three charts to visualize trading performance:
cumulative P&L, P&L by ticker, and win/loss ratio.
"""

CHART_DIR = Path(__file__).resolve().parent.parent / "charts"


def save_chart(fig, name, save, show):
    if save:
        CHART_DIR.mkdir(exist_ok=True)
        fig.savefig(CHART_DIR / f"{name}.png")

    if show:
        plt.show()

    return fig


# Cumulative profit and loss over time
def equity_curve(df, save=True, show=True):
    df = df.sort_values("date")
    pnl = df["pnl"].cumsum()

    fig, ax = plt.subplots()
    ax.plot(pd.to_datetime(df["date"]), pnl)
    ax.set_title("Cumulative P&L")
    ax.set_xlabel("Date")
    ax.set_ylabel("P&L ($)")
    return save_chart(fig, "equity_curve", save, show)


# Total profit and loss for each ticker
def pnl_by_ticker(df, save=True, show=True):
    totals = df.groupby("ticker")["pnl"].sum()

    fig, ax = plt.subplots()
    ax.barh(totals.index, totals.values)
    ax.set_title("P&L by Ticker")
    ax.set_xlabel("P&L ($)")
    return save_chart(fig, "pnl_by_ticker", save, show)


# Percentage of winning and losing trades
def win_loss_ratio(df, save=True, show=True):
    wins = (df["pnl"] > 0).sum()
    losses = (df["pnl"] <= 0).sum()

    fig, ax = plt.subplots()
    ax.pie([wins, losses], labels=["Wins", "Losses"], autopct="%1.1f%%")
    ax.set_title("Win / Loss Ratio")
    return save_chart(fig, "win_loss_ratio", save, show)


# Generate all three charts
def all_charts(df, save=True, show=True):
    equity_curve(df, save, show)
    pnl_by_ticker(df, save, show)
    win_loss_ratio(df, save, show)
