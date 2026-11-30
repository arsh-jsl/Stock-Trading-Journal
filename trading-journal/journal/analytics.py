import pandas as pd

from journal.trade import contract_label


"""
This is the main feature of the MVP which summarizes the user's trades when requested.
This calculates components such as win rate, total P&L, trades, and etc...
"""

def summarize(df):
    if df.empty:
        return {}
    wins = df[df["pnl"] > 0]
    losses = df[df["pnl"] < 0]
    gross_win = wins["pnl"].sum()
    gross_loss = abs(losses["pnl"].sum())

    equity = df["pnl"].cumsum()
    drawdown = equity - equity.cummax().clip(lower=0)

    best, worst = df.loc[df["pnl"].idxmax()], df.loc[df["pnl"].idxmin()]
    return {
        "Total trades": len(df),
        "Winning trades": len(wins),
        "Losing trades": len(losses),
        "Win rate (%)": round(len(wins) / len(df) * 100, 1),
        "Total P&L ($)": round(df["pnl"].sum(), 2),
        "Average % change": round(df["pct_change"].mean(), 2),
        "Average win ($)": round(wins["pnl"].mean(), 2) if len(wins) else 0.0,
        "Average loss ($)": round(losses["pnl"].mean(), 2) if len(losses) else 0.0,
        "Profit factor": round(gross_win / gross_loss, 2) if gross_loss else float("inf"),
        "Max drawdown ($)": round(drawdown.min(), 2),
        "Best trade": f"{contract_label(best)} (${best['pnl']:,.2f})",
        "Worst trade": f"{contract_label(worst)} (${worst['pnl']:,.2f})",
    }


#Seperates them by each ticker (NVDA, AAPL, ETC..)
def pnl_by_ticker(df):
    return df.groupby("ticker")["pnl"].sum().sort_values(ascending=False)


def print_summary(stats):
    if not stats:
        print("No trades yet.")
        return
    print("\n=== Performance Summary ===")
    for k, v in stats.items():
        print(f"{k:<20} {v}")


def daily_pnl(df):
    day = pd.to_datetime(df["date"]).dt.normalize()
    out = df.groupby(day).agg(pnl=("pnl", "sum"), trades=("pnl", "size"))
    out["pnl"] = out["pnl"].round(2)
    return out
