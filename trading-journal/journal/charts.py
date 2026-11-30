
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

"""
Creates charts to visualize trading performance:
cumulative P&L, P&L by ticker, win/loss ratio, and P&L calendar.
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


# Daily profit and loss calendar
def pnl_calendar(df, year=None, save=True, show=True):
    daily = df.copy()
    daily["date"] = pd.to_datetime(daily["date"])
    daily = daily.groupby("date")["pnl"].sum().reset_index()

    if year is None:
        year = daily["date"].dt.year.max()

    daily = daily[daily["date"].dt.year == year].copy()

    daily["weekday"] = daily["date"].dt.weekday
    daily["week"] = (
        daily["date"].dt.dayofyear - 1
        + pd.Timestamp(year=year, month=1, day=1).weekday()
    ) // 7

    limit = max(daily["pnl"].abs().max(), 1)

    fig, ax = plt.subplots(figsize=(14, 6))

    chart = ax.scatter(
        daily["weekday"],
        daily["week"],
        c=daily["pnl"],
        cmap="RdYlGn",
        vmin=-limit,
        vmax=limit,
        marker="s",
        s=250
    )

    for _, row in daily.iterrows():
        ax.annotate(
            row["date"].day,
            (row["weekday"], row["week"]),
            ha="center",
            va="center"
        )

    ax.set_xticks(range(7))
    ax.set_xticklabels(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    ax.invert_yaxis()
    ax.set_title(f"Daily P&L Calendar - {year}")

    fig.colorbar(chart, ax=ax, label="P&L ($)")

    return save_chart(fig, f"pnl_calendar_{year}", save, show)


# Generate all four charts
def all_charts(df, save=True, show=True):
    equity_curve(df, save, show)
    pnl_by_ticker(df, save, show)
    win_loss_ratio(df, save, show)
    pnl_calendar(df, save=save, show=show)
