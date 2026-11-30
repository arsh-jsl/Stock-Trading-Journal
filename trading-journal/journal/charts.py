import calendar
from datetime import date
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Rectangle

from journal.analytics import daily_pnl
from journal.trade import contract_label

CHART_DIR = Path(__file__).resolve().parent.parent / "charts"
GREEN, RED = "#2e9e5b", "#d64545"


def _finish(fig, name, save, show):
    fig.tight_layout()
    if save:
        CHART_DIR.mkdir(exist_ok=True)
        fig.savefig(CHART_DIR / f"{name}.png", dpi=150)
    if show:
        plt.show()
    return fig


def equity_curve(df, save=True, show=True):
    fig, ax = plt.subplots(figsize=(9, 4.5))
    cum = df["pnl"].cumsum()
    ax.plot(pd.to_datetime(df["date"]), cum, marker="o", color="#3b6fd4")
    ax.fill_between(pd.to_datetime(df["date"]), cum, 0, alpha=0.15, color="#3b6fd4")
    ax.axhline(0, color="gray", lw=0.8)
    ax.set(title="Cumulative P&L", xlabel="Date", ylabel="P&L ($)")
    ax.grid(alpha=0.3)
    return _finish(fig, "equity_curve", save, show)


def pnl_per_trade(df, save=True, show=True):
    fig, ax = plt.subplots(figsize=(9, 4.5))
    colors = [GREEN if p >= 0 else RED for p in df["pnl"]]
    labels = [f"{t}\n{pd.to_datetime(d):%m/%d}" for t, d in zip(df["ticker"], df["date"])]
    ax.bar(range(len(df)), df["pnl"], color=colors)
    ax.set_xticks(range(len(df)))
    ax.set_xticklabels(labels, fontsize=8)
    ax.axhline(0, color="gray", lw=0.8)
    ax.set(title="P&L per Trade", ylabel="P&L ($)")
    return _finish(fig, "pnl_per_trade", save, show)


def pnl_by_ticker_chart(df, save=True, show=True):
    totals = df.groupby("ticker")["pnl"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(8, max(3, 0.5 * len(totals) + 1.5)))
    ax.barh(totals.index, totals.values,
            color=[GREEN if v >= 0 else RED for v in totals.values])
    ax.axvline(0, color="gray", lw=0.8)
    ax.set(title="Total P&L by Ticker", xlabel="P&L ($)")
    return _finish(fig, "pnl_by_ticker", save, show)


def win_loss_pie(df, save=True, show=True):
    wins = (df["pnl"] > 0).sum()
    losses = (df["pnl"] <= 0).sum()
    fig, ax = plt.subplots(figsize=(4.5, 4.5))
    ax.pie([wins, losses], labels=["Wins", "Losses"], colors=[GREEN, RED],
           autopct="%1.0f%%", startangle=90)
    ax.set_title("Win / Loss Ratio")
    return _finish(fig, "win_loss", save, show)


def trade_price_chart(trade, history, save=True, show=True):
    day = pd.to_datetime(trade["date"]).strftime("%Y-%m-%d")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(history.index, history["Close"], color="#555")
    if str(trade.get("asset_type", "stock")) == "option":
        ax.axhline(trade["strike"], color="#8a4fd6", ls="--",
                   label=f"Strike ${trade['strike']:g} ({trade['option_type']})")
        ylabel = f"{trade['ticker']} close ($)"
    else:
        ax.axhline(trade["entry_price"], color="#3b6fd4", ls="--",
                   label=f"Entry ${trade['entry_price']:.2f}")
        ax.axhline(trade["exit_price"], color=GREEN if trade["pnl"] >= 0 else RED, ls="--",
                   label=f"Exit ${trade['exit_price']:.2f}")
        ylabel = "Close ($)"
    ax.set(title=f"{contract_label(trade)} - price around trade ({day})", ylabel=ylabel)
    ax.legend()
    ax.grid(alpha=0.3)
    return _finish(fig, f"price_{trade['ticker']}_{day}", save, show)


def _money(x, decimals=0):
    return f"{'-' if x < 0 else '+'}${abs(x):,.{decimals}f}"


def calendar_chart(df, year=None, month=None, save=True, show=True):
    if year is None or month is None:
        latest = pd.to_datetime(df["date"]).max()
        year, month = latest.year, latest.month
    daily = daily_pnl(df)
    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(year, month)

    month_vals = [daily.loc[pd.Timestamp(year, month, d), "pnl"]
                  for w in weeks for d in w
                  if d and pd.Timestamp(year, month, d) in daily.index]
    max_abs = max((abs(v) for v in month_vals), default=1) or 1

    fig, ax = plt.subplots(figsize=(11, 1.05 * len(weeks) + 1.3))
    ax.set_xlim(0, 8)
    ax.set_ylim(len(weeks), -0.7)
    ax.axis("off")
    for c, name in enumerate(["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Week"]):
        ax.text(c + 0.5, -0.35, name, ha="center", va="center", fontweight="bold")

    for r, week in enumerate(weeks):
        week_total, week_has_trades = 0.0, False
        for c, day in enumerate(week):
            if day == 0:
                continue
            ts = pd.Timestamp(year, month, day)
            has = ts in daily.index
            color, alpha = "#eeeeee", 1.0
            if has:
                pnl = daily.loc[ts, "pnl"]
                week_total += pnl
                week_has_trades = True
                color = GREEN if pnl >= 0 else RED
                alpha = 0.3 + 0.6 * abs(pnl) / max_abs
            ax.add_patch(Rectangle((c, r), 1, 1, facecolor=color, alpha=alpha,
                                   edgecolor="white", linewidth=2))
            ax.text(c + 0.07, r + 0.2, str(day), fontsize=9, color="#333", va="center")
            if has:
                n = int(daily.loc[ts, "trades"])
                ax.text(c + 0.5, r + 0.52, _money(pnl), ha="center", va="center",
                        fontsize=11, fontweight="bold")
                ax.text(c + 0.5, r + 0.78, f"{n} trade{'s' if n != 1 else ''}",
                        ha="center", va="center", fontsize=8, color="#222")
        if week_has_trades:
            ax.text(7.5, r + 0.5, _money(week_total), ha="center", va="center",
                    fontsize=11, fontweight="bold", color=GREEN if week_total >= 0 else RED)

    total = sum(month_vals)
    ax.set_title(f"{calendar.month_name[month]} {year}   |   Total P&L: {_money(total, 2)}",
                 fontsize=13, pad=12)
    return _finish(fig, f"calendar_{year}-{month:02d}", save, show)


def all_charts(df, save=True, show=True):
    equity_curve(df, save, show)
    pnl_per_trade(df, save, show)
    pnl_by_ticker_chart(df, save, show)
    win_loss_pie(df, save, show)
