"""MarketPulse dashboard.

This file only displays the snapshot built by main.py.
It never calls a provider and never calculates a return.
"""

from dash import Dash, dcc, html
import plotly.graph_objects as go

from main import build_market_snapshot


INSTRUMENT_COLOR = "#257de0"
BENCHMARK_COLOR = "#f47230"
TEXT_COLOR = "#191919"
MUTED_COLOR = "#666666"
GRID_COLOR = "#e6e6e6"

PAGE_STYLE = {
    "maxWidth": "1000px",
    "margin": "0 auto",
    "padding": "24px",
    "fontFamily": "Arial, sans-serif",
    "color": TEXT_COLOR,
}
ROW_STYLE = {"display": "flex", "flexWrap": "wrap", "gap": "12px", "marginBottom": "12px"}
CARD_STYLE = {
    "flex": "1 1 150px",
    "boxSizing": "border-box",
    "border": f"1px solid {GRID_COLOR}",
    "borderRadius": "8px",
    "padding": "12px 16px",
}
LABEL_STYLE = {"fontSize": "13px", "color": MUTED_COLOR, "marginBottom": "4px"}


def card(label, value, size="16px"):
    """A small box with a label and its value."""
    return html.Div(
        [
            html.Div(label, style=LABEL_STYLE),
            html.Div(value, style={"fontSize": size, "fontWeight": "600"}),
        ],
        style=CARD_STYLE,
    )


def build_figure(snapshot):
    """One chart with the two base 100 series."""
    lines = [
        (snapshot["instrument"]["ticker"], snapshot["instrument_base_100"], INSTRUMENT_COLOR),
        (snapshot["benchmark"]["ticker"], snapshot["benchmark_base_100"], BENCHMARK_COLOR),
    ]

    figure = go.Figure()
    figure.add_hline(y=100, line={"color": MUTED_COLOR, "width": 1, "dash": "dash"})

    for ticker, rows, color in lines:
        figure.add_trace(
            go.Scatter(
                x=[row["date"] for row in rows],
                y=[row["value"] for row in rows],
                mode="lines",
                name=ticker,
                line={"color": color, "width": 2},
                hovertemplate="%{y:.2f}",
            )
        )

    figure.update_layout(
        title="Instrument vs Benchmark - Base 100",
        xaxis_title="Date",
        yaxis_title="Base 100",
        hovermode="x unified",
        plot_bgcolor="white",
        font={"family": "Arial, sans-serif", "color": TEXT_COLOR},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
        margin={"l": 60, "r": 20, "t": 70, "b": 50},
    )
    figure.update_xaxes(showgrid=False, linecolor=GRID_COLOR)
    figure.update_yaxes(gridcolor=GRID_COLOR, zeroline=False)

    return figure


def build_layout(snapshot):
    """The page: context, three performance values, one chart."""
    instrument = snapshot["instrument"]
    benchmark = snapshot["benchmark"]

    context = html.Div(
        [
            card("Provider", snapshot["provider"]),
            card("Instrument", f"{instrument['ticker']} - {instrument['name']}"),
            card("Benchmark", f"{benchmark['ticker']} - {benchmark['name']}"),
            card("Lookback", snapshot["lookback"]),
            card("Interval", snapshot["interval"]),
        ],
        style=ROW_STYLE,
    )

    performance = html.Div(
        [
            card("Instrument return", f"{snapshot['instrument_return']:+.2f}%", "28px"),
            card("Benchmark return", f"{snapshot['benchmark_return']:+.2f}%", "28px"),
            card("Relative performance", f"{snapshot['relative_performance']:+.2f} pts", "28px"),
        ],
        style=ROW_STYLE,
    )

    return html.Div(
        [
            html.H1("MarketPulse"),
            context,
            performance,
            dcc.Graph(figure=build_figure(snapshot)),
        ],
        style=PAGE_STYLE,
    )


app = Dash(__name__, title="MarketPulse")
app.layout = build_layout(build_market_snapshot())


if __name__ == "__main__":
    app.run(debug=False)
