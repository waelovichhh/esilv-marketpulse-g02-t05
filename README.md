# MarketPulse

MarketPulse compares one instrument with its benchmark over the same period.
It answers one question: did the instrument beat its benchmark over the last month?

The result is shown in the terminal and in a Dash dashboard.

- Course: MESIFI472326 - Python, Git, Linux (ESILV A4)
- Team: G02 - T05, see [TEAM.md](TEAM.md)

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
