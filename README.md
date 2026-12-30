# Market Monitor and MarketPulse

This repository contains the two parts of the module MESIFI472326 - Python, Git, Linux (ESILV A4).

- **Market Monitor**: the final project, a live dashboard of prices and risk
- **MarketPulse**: the guided labs, one instrument compared with its benchmark

Team: G02 - T05, see [TEAM.md](TEAM.md)

# Part 1 - Market Monitor (final project)

## Run

On a Linux machine with Python 3.11 or later:

```bash
git clone https://github.com/waelovichhh/esilv-marketpulse-g02-t05
cd esilv-marketpulse-g02-t05
./scripts/run.sh
```

Then open http://127.0.0.1:8050. The script creates the virtual environment, installs the dependencies and starts gunicorn.

## What it shows

- Choose one or several instruments and a period
- Prices in base 100, drawdown and 21-day volatility
- Return, max drawdown, volatility, one-day 99% historical VaR and Sharpe ratio (risk-free rate of 0)
- Automatic refresh every 60 seconds. Prices are cached for 15 minutes, so Yahoo is not called at every refresh

## Data layer

Every source follows the same interface, `PriceSource`, in `src/monitor/data/source.py`.

| Source | Use |
|---|---|
| Yahoo Finance | Default |
| Bloomberg (`blpapi`) | Written, set `PRICE_SOURCE=bloomberg`. Not tested, because it needs a Terminal |
| Teaching sample | Offline fallback, only for AAPL and SP500 |

Order: recent cache, main source, old cache, offline fallback. The page always says where each price comes from.

## Structure

| Folder | Role |
|---|---|
| `src/monitor/data/` | Sources, cache and service |
| `src/monitor/analytics/` | Returns and risk, pure functions |
| `src/monitor/app/` | Dash layout and callback |
| `tests/` | Unit tests, run by the CI |
| `scripts/run.sh` | Installs and starts everything |
| `deploy/market-monitor.service` | systemd service that restarts the dashboard |

Settings are listed in `.env.example`.

## CI

`ci.yml` runs ruff, then pytest, on every push and pull request.
`release.yml` runs the same checks on `main`, then creates the next version tag from the commit messages.

# Part 2 - MarketPulse (labs)

MarketPulse compares one instrument with its benchmark over the same period.
It answers one question: did the instrument beat its benchmark over the last month?

The result is shown in the terminal and in a Dash dashboard.

## What is compared

| Item | Value |
|---|---|
| Instrument | AAPL - Apple Inc. |
| Benchmark | SP500 - S&P 500 |
| Lookback | 1 month |
| Interval | Daily |
| Provider | Yahoo Finance via yfinance |

## Install

```bash
python -m pip install -r requirements.txt
```

The project was developed in GitHub Codespaces (Linux).
An internet connection is needed to reach Yahoo Finance.

## Run

Run the commands from the root of the repository.

Terminal:

```bash
python src/main.py
```

Dashboard, then open http://127.0.0.1:8050 in a browser:

```bash
python src/dashboard.py
```

## Providers

The terminal can use another provider:

```bash
python src/main.py bloomberg
python src/main.py csv
```

| Name | Source | Internet |
|---|---|---|
| `yahoo` (default) | Yahoo Finance via yfinance, an unofficial Python package | needed |
| `bloomberg` | Bloomberg stage - APPROVED_SAMPLE: a teaching file, not a live Bloomberg connection | not needed |
| `csv` | `data/sample/prices.csv`: teaching data | not needed |

The Bloomberg mapping is described in [docs/BLOOMBERG_FIELD_MAPPING.md](docs/BLOOMBERG_FIELD_MAPPING.md).

## How it works

```text
provider -> canonical rows -> analytics -> snapshot -> terminal and dashboard
```

| File | Role |
|---|---|
| `src/providers/` | One file per source. Each one returns the same row format |
| `src/analytics.py` | Date alignment, period return, base 100 and relative performance |
| `src/main.py` | Builds the snapshot once and prints it |
| `src/dashboard.py` | Displays the snapshot, without any calculation |

The values change with the day of the run, because the prices come from Yahoo.

## Evidence

- [Checkpoint A](evidence/checkpoint-a/waelovichhh)
- [Checkpoint B](evidence/checkpoint-b/waelovichhh)
- [Checkpoint C](evidence/checkpoint-c/waelovichhh)
