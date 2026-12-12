"""Render the stats summary as a standalone Markdown report."""

import pandas as pd

from .charts import format_usd


def _pct(value: float) -> str:
    if pd.isna(value):
        return "–"
    arrow = "▲" if value > 0 else "▼" if value < 0 else ""
    return f"{arrow} {value:+.1f}%".strip()


def _big_usd(value: float) -> str:
    for size, suffix in [(1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")]:
        if value >= size:
            return f"${value / size:.2f}{suffix}"
    return f"${value:,.0f}"


def report_markdown(stats: pd.DataFrame, as_of: str) -> str:
    lines = [
        "# Crypto market snapshot",
        "",
        f"_Snapshot as of **{as_of} 00:00 UTC**. Generated on demand from the CoinGecko API._",
        "",
        "| Coin | Price | 1 day | 7 days | 30 days | 1 year | Volatility (30d) | Market cap |",
        "|:--|--:|--:|--:|--:|--:|--:|--:|",
    ]
    for r in stats.itertuples():
        vol = "–" if pd.isna(r.vol_30d) else f"{r.vol_30d:.0f}%"
        lines.append(
            f"| **{r.symbol}** {r.name} | {format_usd(r.price)} | {_pct(r.chg_1d)} | {_pct(r.chg_7d)} | "
            f"{_pct(r.chg_30d)} | {_pct(r.chg_365d)} | {vol} | {_big_usd(r.market_cap)} |"
        )
    lines += [
        "",
        "## Charts",
        "",
        "- `performance.png` — growth of $100 in each coin, rebased to 100 on day one",
        "- `prices.png` — daily price and 30-day moving average, one panel per coin",
        "- `volatility.png` — 30-day annualized volatility per coin",
    ]
    return "\n".join(lines)
