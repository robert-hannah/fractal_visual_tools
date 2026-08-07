# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import dcc, html
from plotly.subplots import make_subplots

# Local
from backtest_result_visualiser.app.components.kpi_tile import panel_title
from backtest_result_visualiser.app.metric_info import PANEL_INFO
from backtest_result_visualiser.app.theme import (
    ACCENT, BENCHMARK, LONG, LOSS, SHORT, TEXT_DIM, WIN,
)
from backtest_result_visualiser.core import DataStore

# How many minute bars to keep when plotting the price line.
PRICE_DOWNSAMPLE_TARGET = 4000


def layout(store: DataStore, run_value) -> html.Div:
    if run_value == "all" or run_value is None:
        rid = store.run_ids[0]
        figure = _aggregate_figure(store)
        scope = f"Aggregated trade density across {len(store.run_ids)} runs"
    else:
        rid = int(run_value)
        figure = _single_run_figure(store, rid)
        scope = f"Trade markers — run {rid:03d}"

    return html.Div([
        html.Div(className="panel", children=[
            panel_title(scope, info=PANEL_INFO["timeline_chart"]),
            dcc.Graph(
                id="timeline-chart",
                figure=figure,
                config={"displayModeBar": True, "scrollZoom": True,
                        "modeBarButtonsToRemove": ["lasso2d", "select2d"]},
                style={"height": "640px"},
            ),
            html.Div(
                "Pick a specific run from the header to see individual trade markers; "
                "the aggregated view shows trade-density across runs.",
                style={"color": TEXT_DIM, "fontSize": "11px", "marginTop": "8px"},
            ),
        ]),
    ])


def _downsample_prices(prices: pd.DataFrame, target: int = PRICE_DOWNSAMPLE_TARGET) -> pd.DataFrame:
    """Even stride downsample to keep plot responsive."""
    if len(prices) <= target:
        return prices
    stride = max(1, len(prices) // target)
    return prices.iloc[::stride]


def _single_run_figure(store: DataStore, run_id: int) -> go.Figure:
    prices = _downsample_prices(store.prices)
    trades = store.run_trades(run_id)

    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.02,
        row_heights=[0.82, 0.18],
        subplot_titles=("BTCUSD price + trade markers", "Trade-density rug"),
    )

    # Price line
    fig.add_trace(go.Scatter(
        x=prices["datetime"], y=prices["close"], mode="lines",
        line=dict(color=BENCHMARK, width=1.2),
        name="BTCUSD",
        hovertemplate="%{x|%Y-%m-%d %H:%M}<br>$%{y:,.0f}<extra></extra>",
    ), row=1, col=1)

    # Sample trades if there are too many to plot individually
    if len(trades) > 5000:
        sampled = trades.sample(n=5000, random_state=0).sort_values("time_of_close_s")
        marker_note = f"showing 5,000 of {len(trades):,} trades (sampled)"
    else:
        sampled = trades
        marker_note = f"showing all {len(trades):,} trades"

    longs = sampled[sampled["direction"] == "Long"]
    shorts = sampled[sampled["direction"] == "Short"]

    # Need entry price to plot markers — look up from prices via close timestamp
    # of the trade. Cheap approach: merge_asof on time_of_close_s.
    px_index = store.prices.set_index("timestamp")["close"]
    sampled = sampled.assign(close_px=sampled["time_of_close_s"].map(px_index).ffill())

    longs = sampled[sampled["direction"] == "Long"]
    shorts = sampled[sampled["direction"] == "Short"]

    fig.add_trace(go.Scatter(
        x=longs["close_time"], y=longs["close_px"],
        mode="markers",
        marker=dict(
            symbol="triangle-up",
            color=np.where(longs["win"], WIN, LOSS),
            size=4 + np.clip(longs["result_value"].abs() * 4, 0, 8),
            opacity=0.7,
            line=dict(width=0),
        ),
        name="Long closes",
        customdata=np.stack([longs["result_value"], longs["result_pct"]], axis=-1),
        hovertemplate=(
            "%{x|%Y-%m-%d %H:%M}<br>"
            "Long close @ $%{y:,.0f}<br>"
            "P&L $%{customdata[0]:.4f} (%{customdata[1]:.2f}%)<extra></extra>"
        ),
    ), row=1, col=1)

    fig.add_trace(go.Scatter(
        x=shorts["close_time"], y=shorts["close_px"],
        mode="markers",
        marker=dict(
            symbol="triangle-down",
            color=np.where(shorts["win"], WIN, LOSS),
            size=4 + np.clip(shorts["result_value"].abs() * 4, 0, 8),
            opacity=0.7,
            line=dict(width=0),
        ),
        name="Short closes",
        customdata=np.stack([shorts["result_value"], shorts["result_pct"]], axis=-1),
        hovertemplate=(
            "%{x|%Y-%m-%d %H:%M}<br>"
            "Short close @ $%{y:,.0f}<br>"
            "P&L $%{customdata[0]:.4f} (%{customdata[1]:.2f}%)<extra></extra>"
        ),
    ), row=1, col=1)

    # Trade-density rug — daily counts as bars
    daily = trades.groupby(trades["close_time"].dt.floor("D"), observed=True).size()
    fig.add_trace(go.Bar(
        x=daily.index, y=daily.values,
        marker_color=ACCENT, marker_line_width=0,
        name="Trades / day",
        hovertemplate="%{x|%Y-%m-%d}<br>%{y} trades<extra></extra>",
    ), row=2, col=1)

    fig.update_yaxes(title_text="Price (USD)", row=1, col=1)
    fig.update_yaxes(title_text="Trades", row=2, col=1)
    fig.update_xaxes(rangeslider=dict(visible=True, thickness=0.04), row=2, col=1)
    fig.update_layout(
        margin=dict(l=60, r=20, t=40, b=20),
        showlegend=True,
        legend=dict(orientation="h", y=1.08),
        annotations=list(fig["layout"]["annotations"]) + [
            dict(text=marker_note, xref="paper", yref="paper",
                 x=0.99, y=0.99, xanchor="right", yanchor="top",
                 showarrow=False, font=dict(color=TEXT_DIM, size=10)),
        ],
    )
    for ann in fig["layout"]["annotations"][:2]:
        ann["font"] = dict(color=TEXT_DIM, size=11)
    return fig


def _aggregate_figure(store: DataStore) -> go.Figure:
    prices = _downsample_prices(store.prices)
    density = store.trade_density

    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.04,
        row_heights=[0.65, 0.35],
        subplot_titles=("BTCUSD price", "Trade density across runs (heatmap)"),
    )

    fig.add_trace(go.Scatter(
        x=prices["datetime"], y=prices["close"], mode="lines",
        line=dict(color=BENCHMARK, width=1.4),
        name="BTCUSD",
        hovertemplate="%{x|%Y-%m-%d %H:%M}<br>$%{y:,.0f}<extra></extra>",
    ), row=1, col=1)

    # Heatmap: rows are runs (sorted), cols are time bins
    fig.add_trace(go.Heatmap(
        x=density.index, y=density.columns, z=density.values.T,
        colorscale=[[0, "#0e1117"], [0.2, "#3a2e1a"], [0.5, "#8a5a18"], [1, ACCENT]],
        showscale=True,
        colorbar=dict(title="Trades", title_font_color=TEXT_DIM,
                       tickfont_color=TEXT_DIM, len=0.4, y=0.16),
        hovertemplate="%{x|%Y-%m-%d}<br>Run %{y}<br>%{z} trades<extra></extra>",
    ), row=2, col=1)

    fig.update_yaxes(title_text="Price (USD)", row=1, col=1)
    fig.update_yaxes(title_text="Run ID", row=2, col=1)
    fig.update_xaxes(rangeslider=dict(visible=True, thickness=0.04), row=2, col=1)
    fig.update_layout(
        margin=dict(l=60, r=20, t=40, b=20),
        showlegend=False,
    )
    for ann in fig["layout"]["annotations"]:
        ann["font"] = dict(color=TEXT_DIM, size=11)
    return fig


def register_callbacks(app, store) -> None:
    # Re-renders fully through tab router on run-selector change
    pass
