
from pathlib import Path
import calendar
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Rectangle

CHART_DIR = Path(__file__).resolve().parent.parent / "charts"

GREEN = "#16A36A"
RED = "#E05252"


def save_chart(fig, name, save, show):
    if save:
        CHART_DIR.mkdir(exist_ok=True)
        fig.savefig(CHART_DIR / f"{name}.png", dpi=300)

    if show:
        plt.show()

    return fig


# Cumulative profit and loss
def equity_curve(df, save=True, show=True):
    df = df.sort_values("date")
    pnl = df["pnl"].cumsum()

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(pd.to_datetime(df["date"]), pnl, color=GREEN, linewidth=2)
    ax.fill_between(pd.to_datetime(df["date"]), pnl, 0, color=gGREEN, alpha=0.1)

    ax.set_title("Cumulative P&L")
    ax.set_xlabel("Date")
    ax.set_ylabel("P&L ($)")
    ax.grid(alpha=0.2)

    return save_chart(fig, "equity_curve", save, show)


# Profit and loss by ticker
def pnl_by_ticker(df, save=True, show=True):
    totals = df.groupby("ticker")["pnl"].sum().sort_values()

    fig, ax = plt.subplots(figsize=(10, 5))
    colors = [GREEN if x >= 0 else RED for x in totals]

    ax.barh(totals.index, totals.values, color=colors)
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
def pnl_calendar(df, year=None, month=None, save=True, show=True):
    if df.empty:
        return None

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()
    daily = df.groupby("date").agg(pnl=("pnl", "sum"), trades=("pnl", "size"))

    if year is None or month is None:
        latest = daily.index.max()
        year, month = latest.year, latest.month

    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(year, month)

    values = [
        daily.loc[pd.Timestamp(year, month, d), "pnl"]
        for week in weeks for d in week
        if d and pd.Timestamp(year, month, d) in daily.index
    ]

    max_pnl = max((abs(x) for x in values), default=1) or 1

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
            if not day:
                continue

            date = pd.Timestamp(year, month, day)
            has_trade = date in daily.index
            color = "#eeeeee"

            if has_trade:
                pnl = daily.loc[date, "pnl"]
                weekly_total += pnl
                color = GREEN if pnl >= 0 else RED

            ax.add_patch(Rectangle(
                (col, row), 1, 1,
                facecolor=color,
                alpha=0.3 + 0.6 * abs(pnl) / max_pnl if has_trade else 1,
                edgecolor="white"
            ))

            ax.text(col + 0.08, row + 0.2, str(day), fontsize=9)

            if has_trade:
                trades = int(daily.loc[date, "trades"])
                ax.text(col + 0.5, row + 0.52, f"${pnl:,.2f}",
                        ha="center", fontsize=10, fontweight="bold")
                ax.text(col + 0.5, row + 0.78, f"{trades} trades",
                        ha="center", fontsize=8)

        if any(day and pd.Timestamp(year, month, day) in daily.index for day in week):
            ax.text(7.5, row + 0.5, f"${weekly_total:,.2f}",
                    ha="center", fontweight="bold",
                    color=GREEN if weekly_total >= 0 else RED)

    total = sum(values)
    ax.set_title(f"{calendar.month_name[month]} {year} | Total P&L: ${total:,.2f}")

    return save_chart(fig, f"calendar_{year}-{month:02d}", save, show)


# Generate all four charts
def all_charts(df, save=True, show=True):
    equity_curve(df, save, show)
    pnl_by_ticker(df, save, show)
    win_loss_ratio(df, save, show)
    pnl_calendar(df, save=save, show=show)
