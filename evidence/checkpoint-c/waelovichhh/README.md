# Checkpoint C - Wael ACHIQ

- GitHub username: waelovichhh
- Branches: docs/bloomberg-mapping (TD09), feature/bloomberg-provider (TD10), feature/dash-dashboard (TD11), feature/final-integration (TD12)
- Main commits:
  - fdc7451 docs: map Bloomberg stage to MarketPulse
  - 2c5625f feat: add Bloomberg provider boundary
  - 54fd6dc feat: add MarketPulse Dash dashboard
  - 1bfac74 chore: prepare MarketPulse final release
- Pull Requests: #3 (TD09), #5 (TD10), #6 (TD11), #7 (TD12)
- Reviewed Pull Request: none. I work alone, so I checked Files changed myself.

## Work completed

I documented the Bloomberg mapping and added a Bloomberg provider that reads the teaching sample.
I added build_market_snapshot(), which calculates everything once for the terminal and the dashboard.
Then I built the Dash dashboard, rewrote the README and tested the project from a fresh clone.

## Final provider

Yahoo Finance via yfinance. The Bloomberg stage uses APPROVED_SAMPLE, not a live Bloomberg connection.

## Main difficulty

Working with several Pull Requests.

## Evidence

- 01_final_market_data.png: final terminal output, cropped from 04_reproducible_run.png
- 02_dash_dashboard.png: the dashboard with both base 100 series
- 03_final_pull_request.png: my Pull Request for the final release (TD12)
- 04_reproducible_run.png: fresh clone, install, terminal and dashboard
