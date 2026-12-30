# Bloomberg Field Mapping

## Access mode

APPROVED_SAMPLE

- Source: data/sample/bloomberg_reference_sample.json
- Reference: labs/10_BLOOMBERG_INSTRUCTOR_REFERENCE.md
- Live connectivity: not demonstrated

The values are illustrative teaching data, not certified Bloomberg observations.

## Market instruments

| Role | Canonical ticker | Bloomberg identifier |
|---|---|---|
| Instrument | AAPL | AAPL US Equity |
| Benchmark | SP500 | SPX Index |

MarketPulse only uses the canonical tickers. The Bloomberg identifiers stay inside the provider.

## Field mapping

| MarketPulse field | Source field or mapping | Status / notes |
|---|---|---|
| date | observation_date | text, YYYY-MM-DD |
| ticker | application mapping | AAPL or SP500 |
| open | open_value | converted to float |
| high | high_value | converted to float |
| low | low_value | converted to float |
| close | close_value | converted to float |
| volume | volume_value | converted to int, always 0 for SPX Index in the sample |

The source fields above are teaching wrapper keys. They are not Bloomberg LIVE field mnemonics.

## Content of the sample

- 2 series with 21 daily observations each
- Same dates in both series, from 2026-09-01 to 2026-09-30
- No missing value

## TD10 handoff

- Access mode: APPROVED_SAMPLE
- Instrument identifier: AAPL US Equity
- Benchmark identifier: SPX Index
- Date representation: text, YYYY-MM-DD
- Input structure: one JSON file with a "series" list, and an "observations" list in each series
- Missing fields: none
- Special normalization notes: rename the wrapper keys, convert prices to float and volume to int, use the canonical ticker
- Expected canonical reference: data/sample/bloomberg_reference_expected.json
