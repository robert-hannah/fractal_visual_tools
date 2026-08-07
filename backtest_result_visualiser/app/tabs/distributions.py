# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import numpy as np
import plotly.graph_objects as go
from dash import dcc, html
from plotly.subplots import make_subplots
from scipy import stats

# Local
from backtest_result_visualiser.app.components.kpi_tile import panel_title
from backtest_result_visualiser.app.metric_info import PANEL_INFO
from backtest_result_visualiser.app.theme import (
    ACCENT, BENCHMARK, LOSS, TEXT_DIM, WIN,
)
from backtest_result_visualiser.core import DataStore

# Constants
PER_RUN_METRICS = [
    ("sharpe", "Sharpe ratio"),
    ("sortino", "Sortino ratio"),
    ("win_rate", "Win rate (%)"),
    ("max_drawdown_pct", "Max drawdown (%)"),
    ("total_return_pct", "Total return (%)"),
    ("total_trades", "Total trades"),
]


def layout(store: DataStore, run_value) -> html.Div:
    # For trade-level histograms: pooled if "all", run-specific otherwise
    if run_value == "all" or run_value is None:
        trades = store.trades
        scope_label = "pooled across all runs"
    else:
        rid = int(run_value)
        trades = store.run_trades(rid)
        scope_label = f"from run {rid:03d}"

    return html.Div([
        html.Div(className="row", children=[
            html.Div(className="col panel", children=[
                panel_title(f"Trade returns (%) — {scope_label}",
                            info=PANEL_INFO["distributions_returns"]),
                dcc.Graph(figure=_returns_distribution(trades),
                          config={"displayModeBar": False},
                          style={"height": "360px"}),
            ]),
            html.Div(className="col panel", children=[
                panel_title(f"Hold durations (minutes, log-x) — {scope_label}",
                            info=PANEL_INFO["distributions_duration"]),
                dcc.Graph(figure=_duration_distribution(trades),
                          config={"displayModeBar": False},
                          style={"height": "360px"}),
            ]),
        ]),
        html.Div(className="panel", children=[
            panel_title("Per-run metric distributions across runs (small multiples)",
                        info=PANEL_INFO["distributions_multiples"]),
            dcc.Graph(figure=_small_multiples(store),
                      config={"displayModeBar": False},
                      style={"height": "440px"}),
        ]),
        html.Div(className="panel", children=[
            panel_title(f"Q-Q plot: trade returns vs normal — {scope_label}",
                        info=PANEL_INFO["distributions_qq"]),
            dcc.Graph(figure=_qq_plot(trades),
                      config={"displayModeBar": False},
                      style={"height": "360px"}),
        ]),
    ])


def _returns_distribution(trades) -> go.Figure:
    pcts = trades["result_pct"].to_numpy()
    if len(pcts) > 200_000:
        idx = np.random.default_rng(0).choice(len(pcts), 200_000, replace=False)
        pcts = pcts[idx]

    fig = go.Figure()
    wins = pcts[pcts > 0]
    losses = pcts[pcts < 0]

    fig.add_trace(go.Histogram(
        x=wins, name="Wins", marker_color=WIN, opacity=0.85, nbinsx=60,
        hovertemplate="%{x:.3f}%<br>%{y:,} trades<extra></extra>",
    ))
    fig.add_trace(go.Histogram(
        x=losses, name="Losses", marker_color=LOSS, opacity=0.85, nbinsx=60,
        hovertemplate="%{x:.3f}%<br>%{y:,} trades<extra></extra>",
    ))

    mean_v = pcts.mean()
    median_v = float(np.median(pcts))
    std_v = pcts.std()

    fig.add_vline(x=mean_v, line_color=ACCENT, line_width=2,
                  annotation_text=f"μ {mean_v:.3f}",
                  annotation_position="top right",
                  annotation_font_color=ACCENT, annotation_font_size=11)
    fig.add_vline(x=median_v, line_color="#e6ecf3", line_width=1, line_dash="dot",
                  annotation_text=f"median {median_v:.3f}",
                  annotation_position="top left",
                  annotation_font_color="#e6ecf3", annotation_font_size=11)
    fig.add_vline(x=mean_v + std_v, line_color="#5b6377", line_width=1, line_dash="dash")
    fig.add_vline(x=mean_v - std_v, line_color="#5b6377", line_width=1, line_dash="dash")

    fig.update_layout(
        barmode="overlay",
        xaxis_title="Per-trade return (%)", yaxis_title="Count",
        margin=dict(l=50, r=20, t=20, b=40),
        legend=dict(orientation="h", y=1.1),
    )
    return fig


def _duration_distribution(trades) -> go.Figure:
    d = trades["duration_minutes"].to_numpy()
    d = d[d > 0]
    log_d = np.log10(d)

    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=log_d, marker_color=ACCENT, opacity=0.85, nbinsx=50,
        hovertemplate="10^%{x:.2f} min<br>%{y:,} trades<extra></extra>",
    ))
    median_log = float(np.median(log_d))
    fig.add_vline(x=median_log, line_color=WIN, line_width=2,
                  annotation_text=f"median {10 ** median_log:.0f}m",
                  annotation_position="top right",
                  annotation_font_color=WIN, annotation_font_size=11)

    # Tick labels: render in natural minutes rather than log
    tick_log = [0, 1, 2, 3, 4]
    tick_lbl = ["1m", "10m", "1h 40m", "16h 40m", "6d 22h"]
    fig.update_xaxes(tickvals=tick_log, ticktext=tick_lbl,
                     title_text="Hold duration (log scale)")
    fig.update_yaxes(title_text="Count")
    fig.update_layout(
        margin=dict(l=50, r=20, t=20, b=50),
        showlegend=False,
    )
    return fig


def _small_multiples(store: DataStore) -> go.Figure:
    metrics = store.metrics
    n_cols = 3
    n_rows = (len(PER_RUN_METRICS) + n_cols - 1) // n_cols
    fig = make_subplots(
        rows=n_rows, cols=n_cols,
        subplot_titles=[label for _, label in PER_RUN_METRICS],
        horizontal_spacing=0.08, vertical_spacing=0.18,
    )

    for i, (key, _label) in enumerate(PER_RUN_METRICS):
        row = i // n_cols + 1
        col = i % n_cols + 1
        series = metrics[key].replace([np.inf, -np.inf], np.nan).dropna()
        fig.add_trace(go.Histogram(
            x=series, nbinsx=20, marker_color=ACCENT, opacity=0.85,
            hovertemplate="%{x}<br>%{y} runs<extra></extra>",
            showlegend=False,
        ), row=row, col=col)
        med = series.median()
        fig.add_vline(x=med, line_color=WIN, line_width=2, row=row, col=col)

    fig.update_layout(
        margin=dict(l=40, r=20, t=40, b=20),
        bargap=0.04,
    )
    for ann in fig["layout"]["annotations"]:
        ann["font"] = dict(color=TEXT_DIM, size=11)
    return fig


def _qq_plot(trades) -> go.Figure:
    pcts = trades["result_pct"].to_numpy()
    if len(pcts) > 50_000:
        idx = np.random.default_rng(0).choice(len(pcts), 50_000, replace=False)
        pcts = pcts[idx]
    # Probability plot returns (osm, osr) where osm are theoretical quantiles
    (osm, osr), (slope, intercept, _r) = stats.probplot(pcts, dist="norm", fit=True)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=osm, y=osr, mode="markers",
        marker=dict(color=ACCENT, size=3, opacity=0.5, line=dict(width=0)),
        name="Sample quantiles",
        hovertemplate="theoretical %{x:.2f}<br>observed %{y:.3f}%<extra></extra>",
    ))
    line_x = np.array([osm.min(), osm.max()])
    fig.add_trace(go.Scatter(
        x=line_x, y=slope * line_x + intercept, mode="lines",
        line=dict(color=BENCHMARK, width=2, dash="dash"),
        name="Normal reference",
    ))
    fig.update_layout(
        xaxis_title="Theoretical quantile (Normal)",
        yaxis_title="Observed trade return (%)",
        margin=dict(l=50, r=20, t=20, b=40),
        legend=dict(orientation="h", y=1.1),
    )
    return fig


def register_callbacks(app, store) -> None:
    pass
