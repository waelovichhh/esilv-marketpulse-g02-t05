"""Market Monitor dashboard.

The callback only reads prices from the data layer, calls the analytics
functions and draws the result.
"""

import logging
import math
import os
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from monitor.analytics import risk
from monitor.data.bloomberg import BloombergSource
from monitor.data.cache import DiskCache
from monitor.data.instruments import INSTRUMENTS
from monitor.data.sample import SampleSource
from monitor.data.service import PriceService
from monitor.data.source import SourceError
from monitor.data.yahoo import YahooSource

logging.basicConfig(level=logging.INFO)

ROOT = Path(__file__).resolve().parents[3]
REFRESH_SECONDS = int(os.environ.get("REFRESH_SECONDS", "60"))
CACHE_SECONDS = int(os.environ.get("CACHE_SECONDS", "900"))
CACHE_DIR = Path(os.environ.get("CACHE_DIR", ROOT / "data" / "processed" / "cache"))
SOURCES = {"yahoo": YahooSource, "bloomberg": BloombergSource}

HISTORY_DAYS = 400  # enough for one year of trading days
PERIODS = {"1 month": 31, "3 months": 92, "6 months": 183, "1 year": 366}

# One fixed color per instrument, whatever the selection.
COLORS = dict(
    zip(
        INSTRUMENTS,
        ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"],
        strict=True,
    )
)
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

service = PriceService(
    main=SOURCES[os.environ.get("PRICE_SOURCE", "yahoo")](),
    fallback=SampleSource(),
    cache=DiskCache(CACHE_DIR, max_age=CACHE_SECONDS),
)


def line_chart(title: str, series: dict[str, pd.Series], suffix: str = "") -> go.Figure:
    figure = go.Figure()
    for ticker, values in series.items():
        figure.add_trace(
            go.Scatter(
                x=values.index,
                y=values,
                mode="lines",
                name=ticker,
                line={"color": COLORS[ticker], "width": 2},
                hovertemplate="%{y:.2f}" + suffix,
            )
        )
    if not series:
        figure.add_annotation(text="No data to show", showarrow=False, font={"color": MUTED})
    figure.update_layout(
        title=title,
        height=340,
        hovermode="x unified",
        showlegend=True,
        plot_bgcolor="white",
        font={"family": "Arial, sans-serif", "color": TEXT},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.0, "xanchor": "right", "x": 1},
        margin={"l": 55, "r": 20, "t": 60, "b": 35},
    )
    figure.update_xaxes(showgrid=False, linecolor=GRID)
    figure.update_yaxes(gridcolor=GRID, zeroline=False, ticksuffix=suffix)
    return figure


def risk_row(ticker: str, year: pd.Series, period: pd.Series) -> list[str]:
    returns = risk.daily_returns(year)
    ratio = risk.sharpe(returns)
    return [
        f"{ticker} - {INSTRUMENTS[ticker].name}",
        f"{period.iloc[-1]:,.2f}",
        f"{risk.period_return(period):+.2%}",
        f"{risk.drawdown(period).min():.2%}",
        f"{risk.annualised_vol(returns):.2%}",
        f"{risk.var_hist(returns):.2%}",
        "n/a" if math.isnan(ratio) else f"{ratio:.2f}",
    ]


def risk_table(rows: list[list[str]], period: str) -> html.Table:
    headers = [
        "Instrument",
        "Last close",
        f"Return ({period})",
        f"Max drawdown ({period})",
        "Volatility (1 year)",
        "VaR 99%, 1 day (1 year)",
        "Sharpe (1 year)",
    ]
    cell = {"padding": "8px 12px", "borderBottom": f"1px solid {GRID}"}

    def align(position: int) -> dict:
        return {**cell, "textAlign": "left" if position == 0 else "right"}

    return html.Table(
        [
            html.Thead(
                html.Tr(
                    [
                        html.Th(text, style={**align(i), "color": MUTED, "fontSize": "13px"})
                        for i, text in enumerate(headers)
                    ]
                )
            ),
            html.Tbody(
                [
                    html.Tr([html.Td(value, style=align(i)) for i, value in enumerate(row)])
                    for row in rows
                ]
            ),
        ],
        style={"width": "100%", "borderCollapse": "collapse", "fontVariantNumeric": "tabular-nums"},
    )


app = Dash(__name__, title="Market Monitor")
server = app.server  # used by gunicorn

app.layout = html.Div(
    [
        html.H1("Market Monitor"),
        html.Div(
            [
                html.Div(
                    [
                        html.Label("Instruments"),
                        dcc.Dropdown(
                            id="tickers",
                            options=[
                                {"label": f"{item.ticker} - {item.name}", "value": item.ticker}
                                for item in INSTRUMENTS.values()
                            ],
                            value=["AAPL", "SP500"],
                            multi=True,
                        ),
                    ],
                    style={"flex": "3 1 320px"},
                ),
                html.Div(
                    [
                        html.Label("Period"),
                        dcc.Dropdown(
                            id="period",
                            options=list(PERIODS),
                            value="3 months",
                            clearable=False,
                        ),
                    ],
                    style={"flex": "1 1 160px"},
                ),
            ],
            style={"display": "flex", "flexWrap": "wrap", "gap": "16px"},
        ),
        html.P(id="status", style={"color": MUTED, "fontSize": "14px"}),
        html.Div(id="risk-table", style={"overflowX": "auto"}),
        dcc.Graph(id="price-chart"),
        dcc.Graph(id="drawdown-chart"),
        dcc.Graph(id="vol-chart"),
        dcc.Interval(id="tick", interval=REFRESH_SECONDS * 1000),
    ],
    style={
        "maxWidth": "1100px",
        "margin": "0 auto",
        "padding": "24px",
        "fontFamily": "Arial, sans-serif",
        "color": TEXT,
    },
)


@app.callback(
    Output("price-chart", "figure"),
    Output("drawdown-chart", "figure"),
    Output("vol-chart", "figure"),
    Output("risk-table", "children"),
    Output("status", "children"),
    Input("tickers", "value"),
    Input("period", "value"),
    Input("tick", "n_intervals"),
)
def refresh(tickers: list[str] | None, period: str, _: int | None):
    """Runs when a selector changes and at every tick of the clock."""
    end = date.today()
    start = end - timedelta(days=HISTORY_DAYS)
    prices, drawdowns, vols, rows, notes = {}, {}, {}, [], []

    for ticker in tickers or []:
        try:
            loaded = service.load(ticker, start, end)
        except SourceError as exc:
            logging.warning("no data for %s: %s", ticker, exc)
            notes.append(f"{ticker}: no data available")
            continue

        close = loaded.frame["close"]
        first_day = close.index[-1] - timedelta(days=PERIODS[period])
        shown = close[close.index >= first_day]
        year = close.iloc[-(risk.TRADING_DAYS + 1) :]

        prices[ticker] = risk.base_100(shown)
        drawdowns[ticker] = risk.drawdown(shown) * 100
        vol = risk.rolling_vol(risk.daily_returns(close)) * 100
        vols[ticker] = vol[vol.index >= first_day]
        rows.append(risk_row(ticker, year, shown))
        notes.append(f"{ticker}: {loaded.origin}, last price {close.index[-1]:%Y-%m-%d}")

    status = f"Updated at {datetime.now():%H:%M:%S}. " + " | ".join(
        notes or ["Choose at least one instrument"]
    )
    return (
        line_chart(f"Price, base 100 ({period})", prices),
        line_chart(f"Drawdown ({period})", drawdowns, "%"),
        line_chart("Annualised volatility, 21-day window", vols, "%"),
        risk_table(rows, period),
        status,
    )


if __name__ == "__main__":
    app.run(debug=False)
