# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard
from dataclasses import dataclass
from typing import Callable

# Package
import dash
import numpy as np
import plotly.graph_objects as go
from dash import Input, Output, State, dash_table, dcc, html, no_update

# Local
from backtest_result_visualiser.app.components.formatting import (
    fmt_duration_minutes, fmt_money, fmt_number, fmt_pct, tone_for_value,
)
from backtest_result_visualiser.app.components.kpi_tile import kpi_tile, panel_title
from backtest_result_visualiser.app.metric_info import METRIC_INFO, PANEL_INFO
from backtest_result_visualiser.app.theme import (
    ACCENT, LONG, LOSS, SHORT, TEXT_DIM, WIN,
)
from backtest_result_visualiser.core import DataStore


@dataclass(frozen=True)
class MetricSpec:
    key: str
    label: str
    formatter: Callable[[float], str]
    tone_high_good: bool | None = True


METRIC_GROUPS: dict[str, list[MetricSpec]] = {
    "Counts": [
        MetricSpec("total_trades", "Total Trades", lambda v: fmt_number(v, 0), None),
        MetricSpec("long_trades", "Longs", lambda v: fmt_number(v, 0), None),
        MetricSpec("short_trades", "Shorts", lambda v: fmt_number(v, 0), None),
        MetricSpec("long_short_ratio", "Long/Short Ratio", lambda v: fmt_number(v, 2), None),
    ],
    "Outcomes": [
        MetricSpec("win_rate", "Win Rate", lambda v: fmt_pct(v, 1), True),
        MetricSpec("loss_rate", "Loss Rate", lambda v: fmt_pct(v, 1), False),
        MetricSpec("profit_factor", "Profit Factor", lambda v: fmt_number(v, 2), True),
        MetricSpec("expectancy", "Expectancy ($)", lambda v: fmt_money(v, 4, sign=True), True),
    ],
    "Returns": [
        MetricSpec("avg_win_pct", "Avg Win %", lambda v: fmt_pct(v, 3), True),
        MetricSpec("avg_loss_pct", "Avg Loss %", lambda v: fmt_pct(v, 3), False),
        MetricSpec("avg_win_value", "Avg Win $", lambda v: fmt_money(v, 4), True),
        MetricSpec("avg_loss_value", "Avg Loss $", lambda v: fmt_money(v, 4), False),
        MetricSpec("best_trade_value", "Best Trade $", lambda v: fmt_money(v, 4, sign=True), True),
        MetricSpec("worst_trade_value", "Worst Trade $", lambda v: fmt_money(v, 4, sign=True), False),
    ],
    "Duration": [
        MetricSpec("avg_hold_minutes", "Avg Hold", fmt_duration_minutes, None),
        MetricSpec("median_hold_minutes", "Median Hold", fmt_duration_minutes, None),
        MetricSpec("longest_hold_minutes", "Longest Hold", fmt_duration_minutes, None),
        MetricSpec("shortest_hold_minutes", "Shortest Hold", fmt_duration_minutes, None),
    ],
    "Cadence": [
        MetricSpec("avg_gap_minutes", "Avg Gap", fmt_duration_minutes, None),
        MetricSpec("longest_gap_minutes", "Longest Gap", fmt_duration_minutes, None),
        MetricSpec("trades_per_day", "Trades / Day", lambda v: fmt_number(v, 1), None),
        MetricSpec("time_in_market_pct", "Time in Market", lambda v: fmt_pct(v, 1), None),
    ],
    "Streaks": [
        MetricSpec("max_consecutive_wins", "Max Win Streak", lambda v: fmt_number(v, 0), True),
        MetricSpec("max_consecutive_losses", "Max Loss Streak", lambda v: fmt_number(v, 0), False),
    ],
    "Risk-Adjusted": [
        MetricSpec("sharpe", "Sharpe (daily)", lambda v: fmt_number(v, 2), True),
        MetricSpec("per_trade_sharpe", "Sharpe (per-trade)", lambda v: fmt_number(v, 2), True),
        MetricSpec("nw_sharpe", "Sharpe (Newey-West)", lambda v: fmt_number(v, 2), True),
        MetricSpec("sortino", "Sortino", lambda v: fmt_number(v, 2), True),
        MetricSpec("calmar", "Calmar", lambda v: fmt_number(v, 2), True),
        MetricSpec("recovery_factor", "Recovery Factor", lambda v: fmt_number(v, 2), True),
        MetricSpec("ulcer_index", "Ulcer Index", lambda v: fmt_number(v, 2), False),
        MetricSpec("max_drawdown_pct", "Max Drawdown", lambda v: fmt_pct(v, 2), False),
    ],
}

N_DIST_BINS = 20


def layout(store: DataStore, run_value) -> html.Div:
    metrics = store.metrics
    is_all = run_value == "all" or run_value is None

    groups = []
    for group_name, specs in METRIC_GROUPS.items():
        tiles = []
        for spec in specs:
            if is_all:
                value = metrics[spec.key].replace([np.inf, -np.inf], np.nan).median()
                sigma = metrics[spec.key].replace([np.inf, -np.inf], np.nan).std()
                delta = f"σ {fmt_number(sigma, 2)}"
            else:
                rid = int(run_value)
                value = metrics.loc[rid, spec.key]
                delta = f"run {rid:03d}"
            tone = "default"
            if spec.tone_high_good is not None:
                tone = tone_for_value(value, good_high=spec.tone_high_good)
            tiles.append(kpi_tile(
                spec.label, spec.formatter(value), delta=delta, tone=tone,
                tile_id={"type": "metric-tile", "key": spec.key},
                clickable=True,
                info=METRIC_INFO.get(spec.key),
            ))
        groups.append(html.Div(className="panel", children=[
            html.Div(group_name, className="panel-title"),
            html.Div(tiles, className="kpi-grid"),
        ]))

    return html.Div([
        html.Div("Click any tile to see its distribution. Click any bar in that "
                 "distribution to highlight the runs in that bucket across every tab.",
                 style={"color": TEXT_DIM, "fontSize": "11px", "marginBottom": "12px",
                        "letterSpacing": "1px", "textTransform": "uppercase"}),
        html.Div(groups),

        html.Div(id="metric-distribution-panel", className="panel",
                 style={"display": "none"}),

        html.Div(className="row", children=[
            html.Div(className="col panel", children=[
                panel_title("Long vs Short performance", info=PANEL_INFO["metrics_long_short"]),
                dcc.Graph(figure=_long_short_figure(store, run_value),
                          config={"displayModeBar": False},
                          style={"height": "300px"}),
            ]),
            html.Div(className="col panel", children=[
                panel_title("Win/loss size asymmetry", info=PANEL_INFO["metrics_asymmetry"]),
                dcc.Graph(figure=_win_loss_asymmetry(store, run_value),
                          config={"displayModeBar": False},
                          style={"height": "300px"}),
            ]),
        ]),

        html.Div(className="panel", children=[
            html.Div("Trade log (current run)", className="panel-title"),
            _trade_table(store, run_value),
        ]),
    ])


def _long_short_figure(store: DataStore, run_value) -> go.Figure:
    metrics = store.metrics
    is_all = run_value == "all" or run_value is None
    if is_all:
        long_wr = metrics["long_win_rate"].median()
        short_wr = metrics["short_win_rate"].median()
        long_avg = metrics["long_avg_return_value"].median()
        short_avg = metrics["short_avg_return_value"].median()
        long_count = metrics["long_trades"].median()
        short_count = metrics["short_trades"].median()
    else:
        rid = int(run_value)
        long_wr = metrics.loc[rid, "long_win_rate"]
        short_wr = metrics.loc[rid, "short_win_rate"]
        long_avg = metrics.loc[rid, "long_avg_return_value"]
        short_avg = metrics.loc[rid, "short_avg_return_value"]
        long_count = metrics.loc[rid, "long_trades"]
        short_count = metrics.loc[rid, "short_trades"]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Long", x=["Win rate (%)", "Avg trade ($×100)", "Count (/1000)"],
        y=[long_wr, long_avg * 100, long_count / 1000],
        marker_color=LONG,
        hovertemplate="%{x}<br>%{y:.2f}<extra>Long</extra>",
    ))
    fig.add_trace(go.Bar(
        name="Short", x=["Win rate (%)", "Avg trade ($×100)", "Count (/1000)"],
        y=[short_wr, short_avg * 100, short_count / 1000],
        marker_color=SHORT,
        hovertemplate="%{x}<br>%{y:.2f}<extra>Short</extra>",
    ))
    fig.update_layout(barmode="group", margin=dict(l=40, r=20, t=20, b=40),
                      legend=dict(orientation="h", y=1.15))
    return fig


def _win_loss_asymmetry(store: DataStore, run_value) -> go.Figure:
    trades = store.trades if (run_value == "all" or run_value is None) else store.run_trades(int(run_value))
    wins = trades.loc[trades["result_value"] > 0, "result_value"].to_numpy()
    losses = trades.loc[trades["result_value"] < 0, "result_value"].to_numpy()

    fig = go.Figure()
    fig.add_trace(go.Histogram(x=wins, name="Wins", marker_color=WIN, opacity=0.85,
                               nbinsx=40, hovertemplate="$%{x:.4f}<br>%{y} trades<extra></extra>"))
    fig.add_trace(go.Histogram(x=losses, name="Losses", marker_color=LOSS, opacity=0.85,
                               nbinsx=40, hovertemplate="$%{x:.4f}<br>%{y} trades<extra></extra>"))
    fig.update_layout(
        barmode="overlay",
        xaxis_title="Trade P&L ($)", yaxis_title="Count",
        margin=dict(l=40, r=20, t=20, b=40),
        legend=dict(orientation="h", y=1.15),
    )
    return fig


def _trade_table(store: DataStore, run_value) -> html.Div:
    if run_value == "all" or run_value is None:
        rid = store.run_ids[0]
    else:
        rid = int(run_value)
    trades = store.run_trades(rid).head(200)

    df = trades[["uid", "direction", "size_value", "result_value", "result_pct",
                 "duration_minutes", "close_time"]].copy()
    df["close_time"] = df["close_time"].dt.strftime("%Y-%m-%d %H:%M")
    df["result_value"] = df["result_value"].round(4)
    df["result_pct"] = df["result_pct"].round(3)
    df["size_value"] = df["size_value"].round(2)

    return html.Div([
        html.Div(f"showing first 200 trades of run {rid:03d}",
                 style={"color": TEXT_DIM, "fontSize": "11px",
                        "marginBottom": "8px", "fontFamily": "JetBrains Mono, monospace"}),
        dash_table.DataTable(
            columns=[
                {"name": "Trade ID", "id": "uid"},
                {"name": "Direction", "id": "direction"},
                {"name": "Size $", "id": "size_value", "type": "numeric"},
                {"name": "P&L $", "id": "result_value", "type": "numeric"},
                {"name": "P&L %", "id": "result_pct", "type": "numeric"},
                {"name": "Duration (m)", "id": "duration_minutes", "type": "numeric"},
                {"name": "Closed", "id": "close_time"},
            ],
            data=df.to_dict("records"),
            page_size=15,
            sort_action="native",
            style_header={
                "backgroundColor": "#222a39", "color": "#8a93a6", "border": "none",
                "fontWeight": "600", "textTransform": "uppercase", "fontSize": "10px",
                "letterSpacing": "1px",
            },
            style_cell={
                "backgroundColor": "#1a1f2b", "color": "#e6ecf3", "border": "none",
                "padding": "8px 10px", "fontFamily": "JetBrains Mono, monospace",
                "fontSize": "11px",
            },
            style_data_conditional=[
                {"if": {"filter_query": "{result_value} > 0", "column_id": "result_value"},
                 "color": WIN},
                {"if": {"filter_query": "{result_value} < 0", "column_id": "result_value"},
                 "color": LOSS},
            ],
            style_as_list_view=True,
        ),
    ])


# ------------------------------------------------------- distribution helpers

def _bin_data(store: DataStore, metric_key: str) -> tuple:
    """Return (series, edges, counts, run_ids_per_bin) for the metric."""
    series = store.metrics[metric_key].replace([np.inf, -np.inf], np.nan).dropna()
    counts, edges = np.histogram(series.values, bins=N_DIST_BINS)
    run_ids_per_bin: list[list[int]] = []
    for i in range(len(edges) - 1):
        left, right = edges[i], edges[i + 1]
        if i == len(edges) - 2:
            mask = (series >= left) & (series <= right)
        else:
            mask = (series >= left) & (series < right)
        run_ids_per_bin.append([int(x) for x in series.index[mask].tolist()])
    return series, edges, counts, run_ids_per_bin


def _label_for(metric_key: str) -> str:
    for specs in METRIC_GROUPS.values():
        for s in specs:
            if s.key == metric_key:
                return s.label
    return metric_key


def _distribution_figure(store: DataStore, metric_key: str, selected_bin: int | None) -> go.Figure:
    series, edges, counts, run_ids_per_bin = _bin_data(store, metric_key)
    centres = (edges[:-1] + edges[1:]) / 2
    widths = edges[1:] - edges[:-1]

    median_v = float(np.median(series))
    mean_v = float(series.mean())

    # Colour: highlight only the selected bar, mute the rest. If nothing selected, all accent.
    if selected_bin is None:
        colors = [ACCENT] * len(centres)
    else:
        colors = ["#4a5163"] * len(centres)
        if 0 <= selected_bin < len(centres):
            colors[selected_bin] = ACCENT

    fig = go.Figure(go.Bar(
        x=centres, y=counts, width=widths,
        marker=dict(color=colors, line=dict(width=0)),
        customdata=[[i, len(rs)] for i, rs in enumerate(run_ids_per_bin)],
        hovertemplate=("%{x:.3g}<br>%{y} runs<br>"
                       "<span style='color:#f5a524'>click to highlight</span><extra></extra>"),
    ))
    fig.add_vline(x=median_v, line_color=WIN, line_width=2,
                  annotation_text=f"median {median_v:.3g}",
                  annotation_position="top left",
                  annotation_font_color=WIN, annotation_font_size=11)
    fig.add_vline(x=mean_v, line_color="#8a93a6", line_width=1, line_dash="dash",
                  annotation_text=f"mean {mean_v:.3g}",
                  annotation_position="top right",
                  annotation_font_color=TEXT_DIM, annotation_font_size=11)
    fig.update_layout(
        xaxis_title=metric_key, yaxis_title="Number of runs",
        margin=dict(l=50, r=20, t=20, b=40),
        showlegend=False,
        bargap=0.04,
    )
    return fig


# ------------------------------------------------------- callbacks

def register_callbacks(app, store: DataStore) -> None:

    # Tile click → set the displayed metric and clear any prior bin selection
    @app.callback(
        Output("current-dist-metric", "data"),
        Output("current-dist-bin", "data", allow_duplicate=True),
        Output("highlighted-runs", "data", allow_duplicate=True),
        Input({"type": "metric-tile", "key": dash.ALL}, "n_clicks"),
        prevent_initial_call=True,
    )
    def _on_tile_click(_clicks):
        triggered = dash.callback_context.triggered_id
        if not triggered or not isinstance(triggered, dict):
            return no_update, no_update, no_update
        # Guard: tiles fire with n_clicks=None at register time; ignore those
        if not any(_clicks):
            return no_update, no_update, no_update
        return triggered.get("key"), None, []

    # Re-render the distribution panel whenever metric or selected bin changes
    @app.callback(
        Output("metric-distribution-panel", "children"),
        Output("metric-distribution-panel", "style"),
        Input("current-dist-metric", "data"),
        Input("current-dist-bin", "data"),
    )
    def _render_dist_panel(metric_key, selected_bin):
        if not metric_key:
            return [], {"display": "none"}
        label = _label_for(metric_key)
        note = ("Click a bar to highlight those runs everywhere."
                if selected_bin is None
                else f"Highlighting runs in the orange bin. Visit Equity or "
                     f"vs Buy & Hold to see them stand out.")
        return [
            html.Div(style={"display": "flex", "alignItems": "center",
                            "justifyContent": "space-between"},
                     children=[
                         panel_title(f"Distribution: {label} across {len(store.run_ids)} runs",
                                     info=METRIC_INFO.get(metric_key)),
                         html.Span(note, style={"color": TEXT_DIM, "fontSize": "11px"}),
                     ]),
            dcc.Graph(
                id="dist-graph",
                figure=_distribution_figure(store, metric_key, selected_bin),
                config={"displayModeBar": False},
                style={"height": "320px"},
            ),
        ], {"display": "block"}

    # Bin click → update selection store + highlighted runs
    @app.callback(
        Output("current-dist-bin", "data"),
        Output("highlighted-runs", "data"),
        Input("dist-graph", "clickData"),
        State("current-dist-metric", "data"),
        prevent_initial_call=True,
    )
    def _on_bin_click(click_data, metric_key):
        if not click_data or not metric_key:
            return no_update, no_update
        try:
            bin_index = int(click_data["points"][0]["customdata"][0])
        except (KeyError, IndexError, ValueError, TypeError):
            return no_update, no_update
        _series, _edges, _counts, run_ids_per_bin = _bin_data(store, metric_key)
        if not (0 <= bin_index < len(run_ids_per_bin)):
            return no_update, no_update
        return bin_index, run_ids_per_bin[bin_index]
