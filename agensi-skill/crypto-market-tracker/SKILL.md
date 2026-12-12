---
name: crypto-market-tracker
description: Track cryptocurrency market data on demand — fetch daily price, market cap, and 24h volume for any coins from the CoinGecko API, then generate comparison charts and a Markdown stats report. Use this when the user wants to track crypto prices, pull daily BTC/ETH/SOL/XRP data, compare coin performance or volatility, build a crypto market snapshot, generate cryptocurrency price charts, or update a crypto price CSV.
---

# Crypto Market Tracker

Fetch daily market data for one or more cryptocurrencies from the public
[CoinGecko API](https://www.coingecko.com/en/api) and turn it into charts and a
stats report — in a single command, with no scheduler, account, or API key
required (an optional key only raises the rate limit).

## What it does

Given a set of coins and a time window, it produces:

- a **stats table** — price; 1-day / 7-day / 30-day / 1-year change; 30-day
  annualized volatility; market cap;
- three **PNG charts** — performance, price with 30-day moving average, and
  volatility;
- a **`history.csv`** dataset and a **`report.md`** write-up.

## When to use it

Use it when the user asks to track crypto prices, pull daily market data for
specific coins (BTC, ETH, SOL, XRP, or any CoinGecko coin), compare how coins
have performed over days/weeks/a year, see which coin is most or least
volatile, generate cryptocurrency price charts, or build a market snapshot or
report.

## Inputs

The entry point `scripts/track.py` accepts:

| Argument | Default | Meaning |
|:--|:--|:--|
| `--coins` | `bitcoin,ethereum,ripple` | Comma-separated coins. Each item is a CoinGecko id (`bitcoin`) or an `id:SYMBOL:Name` triple (`bitcoin:BTC:Bitcoin`). Bare ids have their symbol and name looked up automatically. |
| `--days` | `365` | Days of daily history to fetch (clamped to 365, the public-API maximum). |
| `--vs-currency` | `usd` | Quote currency, e.g. `usd`, `eur`. |
| `--out` | `output` | Directory for the data, charts, and report. |

## Setup

Install dependencies once (Python 3.11+), using the `requirements.txt` at the
root of this skill:

```bash
pip install -r requirements.txt
```

## How to run

1. **Map the request to coins.** If the user names coins informally
   ("Bitcoin", "XRP", "Solana"), convert them to CoinGecko ids (see
   **Finding coin ids**). Decide the window (`--days`) and currency.
2. **Run the script**, pointing `--out` at a working directory:

   ```bash
   python scripts/track.py --coins bitcoin,ethereum,ripple --days 365 --out output
   ```

   Another example — explicit labels, a shorter window, custom output:

   ```bash
   python scripts/track.py --coins "bitcoin:BTC:Bitcoin,solana:SOL:Solana" --days 90 --out snapshot
   ```
3. **Read the result.** The Markdown stats table is printed to stdout and
   saved to `<out>/report.md`. Summarize it in plain language for the user:
   name the best and worst performers and anything notable (e.g. unusually high
   volatility).
4. **Reference the charts** when a visual helps: `performance.png` for
   "how have they done over time", `volatility.png` for "which is riskiest",
   `prices.png` for a single coin's trend. Point the user to `history.csv` for
   the raw numbers.

## Outputs

Written into the `--out` directory:

| File | Contents |
|:--|:--|
| `report.md` | The stats table (same text printed to stdout). |
| `history.csv` | One row per coin per day: `date, coin, price_usd, market_cap_usd, volume_usd`. |
| `performance.png` | Growth of $100 in each coin, rebased to 100 on day one. |
| `prices.png` | Daily price and 30-day moving average, one panel per coin. |
| `volatility.png` | 30-day annualized volatility per coin. |

## Boundaries — what this skill must not do

- **Do not touch Git.** Do not commit, push, pull, create branches, or change
  any Git configuration. This skill only reads market data and writes files
  into the `--out` directory.
- **Do not write outside the output directory.** All artifacts go under
  `--out`; do not modify the user's other files.
- **Do not give financial advice.** Report the data factually. This is market
  data for analysis, not investment advice.
- **Do not fabricate data.** Only report numbers the script actually returns.
  If the CoinGecko request fails, say so rather than inventing values.
- **Do not send user data anywhere** except the CoinGecko API requests the
  script makes.

## Finding coin ids

A coin's id is the slug in its CoinGecko URL:
`coingecko.com/en/coins/solana` -> `solana`. Common ones:

| Coin | id |
|:--|:--|
| Bitcoin | `bitcoin` |
| Ethereum | `ethereum` |
| XRP | `ripple` |
| Solana | `solana` |
| Dogecoin | `dogecoin` |
| Cardano | `cardano` |

For anything else, pass the bare id — the script looks up the symbol and name.

## Notes and limits

- **Data source:** CoinGecko's free public API. Each row is the market snapshot
  at 00:00 UTC, so days are directly comparable. Requests back off and retry on
  rate-limit responses and pause briefly between coins. Set `COINGECKO_API_KEY`
  in the environment for a higher rate limit; it is optional.
- **History window:** the public API serves at most **365 days** of daily data.
  Larger `--days` values are clamped to 365.
- **1-year change** needs a price point a full 365 days before the latest one.
  A single 365-day fetch is always one day short, so "1 year" reads `–` on a
  first run; it populates once re-runs in the same `--out` directory accumulate
  more than 365 days in `history.csv` (the merge keeps old rows).
- **Re-runs are incremental:** if `history.csv` already exists in `--out`, only
  the missing recent days are fetched and merged.

## Layout

```
SKILL.md              this file (skill instructions + metadata)
requirements.txt      Python dependencies
scripts/
  track.py            single on-demand entry point
  market/
    fetch.py          CoinGecko API client and history merging
    analyze.py        returns, moving averages, volatility
    charts.py         the three PNG charts
    report.py         the Markdown stats report
```
