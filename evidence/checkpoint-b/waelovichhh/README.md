# Checkpoint B - Wael ACHIQ

- GitHub username: waelovichhh
- Branches: feature/market-comparison (TD07), feature/yahoo-provider (TD08)
- Main commits:
  - 21eeaea feat: add reusable market comparison analytics
  - 49fd482 feat: add Yahoo Finance provider
- Pull Requests: #2 (TD07), #4 (TD08)
- Reviewed Pull Request: none yet. I work alone, so I have no teammate's Pull Request to review.

## Work completed

I created src/analytics.py to align the two series and calculate the period return, the base 100 and the relative performance.
Then I added a Yahoo Finance provider. It returns the same row format as the CSV sample, so analytics.py did not change.

## Main difficulty

Switching from one branch to another.

## Evidence

- 01_pull_request.png: my Pull Request for TD07
- 02_code_review.png: missing for now, see "Reviewed Pull Request" above
- 03_yahoo_market_data.png: last rows downloaded from Yahoo for AAPL and SP500
- 04_instrument_benchmark.png: AAPL compared with SP500 over 1 month, daily
