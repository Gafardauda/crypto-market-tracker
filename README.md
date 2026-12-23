# Crypto Market Tracker

![Daily market update](https://github.com/Gafardauda/crypto-market-tracker/actions/workflows/update.yml/badge.svg)

An automated data pipeline that collects daily market data for **Bitcoin (BTC)**, **Ethereum (ETH)**, **JumpToken (JMPT)**, **Solana (SOL)** and **XRP (XRP)** from the [CoinGecko API](https://www.coingecko.com/en/api), stores it as a growing CSV dataset, and rebuilds the charts and stats on this page every day with GitHub Actions.

The project compares large-cap cryptocurrencies with a small-cap token: how differently do they perform over time, and is the smaller token really the more volatile one?

## Latest stats

<!-- STATS:START -->
_Snapshot as of **2026-12-23 00:00 UTC**. Updated automatically every day._

| Coin | Price | 1 day | 7 days | 30 days | 1 year | Volatility (30d) | Market cap |
|:--|--:|--:|--:|--:|--:|--:|--:|
| **BTC** Bitcoin | $48,022 | ▲ +6.7% | ▲ +8.5% | ▼ -21.5% | ▼ -45.7% | 89% | $966.42B |
| **ETH** Ethereum | $1,546 | ▲ +4.1% | ▲ +12.1% | ▼ -10.2% | ▼ -48.5% | 77% | $189.15B |
| **JMPT** JumpToken | $0.3975 | ▲ +2.1% | ▲ +2.7% | ▼ -11.0% | ▼ -43.9% | 40% | $5.87M |
| **SOL** Solana | $60.37 | ▲ +4.1% | ▲ +10.1% | ▼ -14.5% | ▼ -52.0% | 85% | $36.01B |
| **XRP** XRP | $0.7792 | ▲ +3.3% | ▲ +5.2% | ▼ -16.0% | ▼ -59.0% | 73% | $49.67B |
<!-- STATS:END -->

## Charts

### Performance
![Growth of $100 in each coin](charts/performance.png)

### Price and 30-day moving average
![Daily price per coin with 30-day average](charts/prices.png)

### Volatility
![30-day annualized volatility per coin](charts/volatility.png)

## How it works

```
GitHub Actions (daily, 01:30 UTC)
  └─ python -m tracker
       ├─ fetch.py    → CoinGecko API → data/history.csv  (backfills 1 year, then fills any missing days)
       ├─ analyze.py  → returns, moving averages, volatility
       ├─ charts.py   → charts/*.png
       └─ readme.py   → stats table in this README
  └─ commits the updated data and charts
```

- **Weekly insight report:** every Monday at 06:00 WAT, a second workflow ([`weekly-post.yml`](.github/workflows/weekly-post.yml)) summarizes the week (best and worst performer, biggest single-day move, calmest coin), writes a post draft to [`posts/latest.md`](posts/latest.md) with a 7-day chart, and opens a GitHub issue as a reminder to share it.
- **Incremental and self-healing:** each run fetches only the days that are missing, so a skipped day is filled in on the next run.
- **Consistent snapshots:** every row is the market state at 00:00 UTC, so days are directly comparable.
- **Tested:** the metric calculations and data merging are covered by `pytest`, and the tests run before every update.

## Metrics explained

| Metric | Meaning |
|:--|:--|
| **Price** | Value of one coin in US dollars |
| **Market cap** | Price × coins in circulation, the overall size of the coin |
| **% change** | Price now vs. 1, 7, 30 or 365 days ago |
| **30-day moving average** | Average price over the previous 30 days. It smooths out daily noise to show the trend |
| **Volatility (30d)** | Standard deviation of daily log returns over 30 days, scaled to a year (× √365). Higher means bigger price swings |
| **Growth of $100** | Each coin rebased to 100 on the first day so coins with very different prices share one chart |

## Dataset

[`data/history.csv`](data/history.csv) has one row per coin per day:

| Column | Description |
|:--|:--|
| `date` | UTC date of the snapshot |
| `coin` | CoinGecko coin ID |
| `price_usd` | Price in USD |
| `market_cap_usd` | Market capitalization in USD |
| `volume_usd` | 24-hour trading volume in USD |

## Run it locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q              # run the tests
python -m tracker                # fetch data, rebuild charts and README
```

To track different coins, edit [`config.json`](config.json) using the coin IDs shown in CoinGecko URLs (e.g. `coingecko.com/en/coins/solana` → `solana`). New coins are backfilled automatically.

An API key is optional. The public API works without one. For higher rate limits, create a free Demo key at [CoinGecko](https://www.coingecko.com/en/api/pricing) and add it as a repository secret named `COINGECKO_API_KEY`.

## Tech stack

Python · pandas · NumPy · Matplotlib · Requests · pytest · GitHub Actions

---

Data provided by [CoinGecko](https://www.coingecko.com). This is a data analysis project, not financial advice.
