
from pathlib import Path
import calendar
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Rectangle

CHART_DIR = Path(__file__).resolve().parent.parent / "charts"

GREEN = "#16A36A"
RED = "#E05252"

"""
These charts are generated based of off the user's journal.
AI was used to format the graphs (color, sizing, and special characters)
"""

# Save and display charts
def save_chart(fig, name, save, show):
    if save:
        CHART_DIR.mkdir(parents=True, exist_ok=True)
        fig.savefig(CHART_DIR / f"{name}.png", dpi=300)

    if show:
        plt.show()

    return fig


# Cumulative profit and loss
def equity_curve(df, save=True, show=True):
    df = df.sort_values("date")
    dates = pd.to_datetime(df["date"])
    pnl = df["pnl"].cumsum()

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(dates, pnl, color=GREEN)
    ax.fill_between(dates, pnl, color=GREEN, alpha=0.1)

    ax.set_title("Cumulative P&L")
    ax.set_xlabel("Date")
    ax.set_ylabel("P&L ($)")
    ax.grid(alpha=0.2)

    return save_chart(fig, "equity_curve", save, show)


# Profit and loss by ticker
def pnl_by_ticker(df, save=True, show=True):
    totals = df.groupby("ticker")["pnl"].sum().sort_values()
    colors = [GREEN if x >= 0 else RED for x in totals]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(totals.index, totals, color=colors)

    ax.set_title("P&L by Ticker")
    ax.set_xlabel("P&L ($)")
    ax.grid(axis="x", alpha=0.2)

    return save_chart(fig, "pnl_by_ticker", save, show)


# Winning and losing trades
def win_loss_ratio(df, save=True, show=True):
    wins = (df["pnl"] > 0).sum()
    losses = (df["pnl"] <= 0).sum()

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(
        [wins, losses],
        labels=["Wins", "Losses"],
        colors=[GREEN, RED],
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops={"width": 0.4}
    )

    ax.set_title("Win / Loss Ratio")

    return save_chart(fig, "win_loss_ratio", save, show)


# Monthly P&L calendar
def calendar_chart(df, year=None, month=None, save=True, show=True):
    if df.empty:
        return None

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()
    daily = df.groupby("date").agg(
        pnl=("pnl", "sum"),
        trades=("pnl", "size")
    )

    if year is None or month is None:
        year, month = daily.index.max().year, daily.index.max().month

    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(year, month)
    values = daily["pnl"]
    max_pnl = max(values.abs().max(), 1)

    fig, ax = plt.subplots(figsize=(11, 1.05 * len(weeks) + 1.3))
    ax.set_xlim(0, 8)
    ax.set_ylim(len(weeks), -0.7)
    ax.axis("off")

    days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Week"]

    for col, name in enumerate(days):
        ax.text(col + 0.5, -0.35, name, ha="center", fontweight="bold")

    for row, week in enumerate(weeks):
        weekly_total = 0

        for col, day in enumerate(week):
            if day == 0:
                continue

            date = pd.Timestamp(year, month, day)
            pnl = daily.loc[date, "pnl"] if date in daily.index else 0
            trades = daily.loc[date, "trades"] if date in daily.index else 0

            color = GREEN if pnl >= 0 else RED
            alpha = 0.3 + 0.6 * abs(pnl) / max_pnl if trades else 1

            ax.add_patch(Rectangle(
                (col, row), 1, 1,
                facecolor=color if trades else "#eeeeee",
                alpha=alpha,
                edgecolor="white"
            ))

            ax.text(col + 0.08, row + 0.2, str(day), fontsize=9)

            if trades:
                weekly_total += pnl
                ax.text(col + 0.5, row + 0.52, f"${pnl:,.2f}",
                        ha="center", fontsize=10, fontweight="bold")
                ax.text(col + 0.5, row + 0.78, f"{trades} trades",
                        ha="center", fontsize=8)

        if weekly_total != 0:
            ax.text(7.5, row + 0.5, f"${weekly_total:,.2f}",
                    ha="center", fontweight="bold",
                    color=GREEN if weekly_total > 0 else RED)

    month_total = sum(
        daily.loc[
            (daily.index.year == year) & (daily.index.month == month), "pnl"
        ]
    )

    ax.set_title(
        f"{calendar.month_name[month]} {year} | Total P&L: ${month_total:,.2f}"
    )

    return save_chart(fig, f"calendar_{year}-{month:02d}", save, show)


# Generate all four charts
def all_charts(df, save=True, show=True):
    if df.empty:
        print("No trades available.")
        return

    equity_curve(df, save, show)
    pnl_by_ticker(df, save, show)
    win_loss_ratio(df, save, show)
    calendar_chart(df, save=save, show=show)
