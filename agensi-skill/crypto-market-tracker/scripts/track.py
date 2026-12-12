#!/usr/bin/env python3
"""Fetch crypto market data on demand and build charts + a Markdown report.

Single entry point for the Crypto Market Tracker skill. Replaces the original
scheduled GitHub Actions pipeline with one command an agent can call directly.

Examples
--------
    # Three coins, one year of history, written to ./output
    python track.py --coins bitcoin,ethereum,ripple

    # Explicit labels and a shorter window, custom output directory
    python track.py --coins "bitcoin:BTC:Bitcoin,solana:SOL:Solana" \\
        --days 90 --out ./snapshot

Each --coins item is either a bare CoinGecko id ("bitcoin") or a fully
qualified "id:SYMBOL:Name" triple. Bare ids have their symbol and name looked
up from CoinGecko automatically.

Outputs (in the output directory):
    history.csv        one row per coin per day (date, price, market cap, volume)
    performance.png    growth of $100 per coin, rebased to 100
    prices.png         daily price + 30-day moving average, one panel per coin
    volatility.png     30-day annualized volatility per coin
    report.md          the stats table (also printed to stdout)

An optional COINGECKO_API_KEY environment variable raises the rate limit; the
public API works without one.
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

from market.analyze import summary

# CoinGecko's public/demo API serves at most ~365 days of daily-interval
# history; longer ranges return 401. Clamp to stay on the happy path.
MAX_DAILY_DAYS = 365
from market.charts import render_all
from market.fetch import resolve_coin, update_history
from market.report import report_markdown


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Fetch crypto market data on demand and build charts + a Markdown report.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument(
        "--coins", default="bitcoin,ethereum,ripple",
        help="Comma-separated coins. Each is a CoinGecko id ('bitcoin') or an "
             "'id:SYMBOL:Name' triple. Default: bitcoin,ethereum,ripple",
    )
    p.add_argument("--days", type=int, default=365,
                   help="Days of daily history to fetch (default: 365)")
    p.add_argument("--vs-currency", default="usd",
                   help="Quote currency, e.g. usd or eur (default: usd)")
    p.add_argument("--out", default="output", type=Path,
                   help="Output directory for data, charts and report (default: ./output)")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    # The report uses ▲/▼ glyphs; make stdout UTF-8 so printing them does not
    # crash on consoles with a legacy encoding (e.g. Windows cp1252).
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    args = parse_args(argv)
    specs = [s for s in (item.strip() for item in args.coins.split(",")) if s]
    if not specs:
        print("No coins given. Use --coins bitcoin,ethereum,...", file=sys.stderr)
        return 2

    days = args.days
    if days > MAX_DAILY_DAYS:
        print(f"Note: the public CoinGecko API serves at most {MAX_DAILY_DAYS} days of "
              f"daily history; using {MAX_DAILY_DAYS} instead of {days}.")
        days = MAX_DAILY_DAYS

    print(f"Resolving {len(specs)} coin(s)...")
    coins = [resolve_coin(spec) for spec in specs]

    config = {"vs_currency": args.vs_currency, "backfill_days": days, "coins": coins}
    out_dir = args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    history = update_history(out_dir / "history.csv", config)
    stats = summary(history, coins)
    as_of = str(max(history["date"]))

    render_all(history, coins, out_dir)

    report = report_markdown(stats, as_of)
    (out_dir / "report.md").write_text(report + "\n", encoding="utf-8")

    print(f"\nFetched {len(history)} rows through {as_of} for "
          f"{', '.join(c['symbol'] for c in coins)}.")
    print(f"Artifacts written to {out_dir.resolve()}:")
    for name in ("history.csv", "performance.png", "prices.png", "volatility.png", "report.md"):
        print(f"  - {name}")
    print("\n" + report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
