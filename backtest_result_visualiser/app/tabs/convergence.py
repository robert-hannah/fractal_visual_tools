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

# Local
from backtest_result_visualiser.app.components.formatting import fmt_number, fmt_pct
from backtest_result_visualiser.app.components.kpi_tile import kpi_grid, kpi_tile, panel_title
from backtest_result_visualiser.app.metric_info import PANEL_INFO
from backtest_result_visualiser.app.theme import (
    ACCENT, BAND_INNER, BENCHMARK, LOSS, TEXT_DIM, WIN,
)
from backtest_result_visualiser.core import DataStore
from backtest_result_visualiser.core.aggregates import convergence_trace

CONVERGENCE_METRICS = [
    ("sharpe", "Sharpe ratio", 0.1),
    ("sortino", "Sortino ratio", 0.1),
    ("win_rate", "Win rate (%)", 0.5),
    ("total_return_pct", "Total return (%)", 1.0),
    ("max_drawdown_pct", "Max drawdown (%)", 0.5),
    ("profit_factor", "Profit factor", 0.05),
]


def layout(store: DataStore, run_value) -> html.Div:
    metrics = store.metrics
    verdicts = []

    summary_tiles = []
    for key, label, threshold in CONVERGENCE_METRICS:
        trace = convergence_trace(metrics, key)
        final_sem = trace["sem"].iloc[-1]
        converged_n = _find_convergence_n(trace, threshold)
        verdicts.append((key, label, threshold, converged_n, final_sem))
        delta = f"SEM ±{final_sem:.3f}"
        tone = "positive" if converged_n is not None else "negative"
        text = f"@ N={converged_n}" if converged_n else "not yet"
        summary_tiles.append(kpi_tile(label, text, delta=delta, tone=tone))

    return html.Div([
        html.Div("Convergence verdict per metric — threshold defines what 'stable' means",
                 style={"color": TEXT_DIM, "fontSize": "11px", "marginBottom": "12px",
                        "letterSpacing": "1px", "textTransform": "uppercase"}),
        kpi_grid(*summary_tiles),

        html.Div(className="panel", children=[
            panel_title("Running median + IQR band as N (runs included) increases",
                        info=PANEL_INFO["convergence_grid"]),
            dcc.Graph(figure=_convergence_grid(metrics),
                      config={"displayModeBar": False},
                      style={"height": "620px"}),
        ]),
        html.Div(className="panel", children=[
            panel_title("Standard error of the mean — how tightly the mean is pinned down",
                        info=PANEL_INFO["convergence_sem"]),
            dcc.Graph(figure=_sem_figure(metrics),
                      config={"displayModeBar": False},
                      style={"height": "360px"}),
        ]),
    ])


def _find_convergence_n(trace, threshold: float) -> int | None:
    """First N such that the running median stays within `threshold` of the final
    median for the remainder of the run."""
    final = trace["median"].iloc[-1]
    diffs = (trace["median"] - final).abs()
    # Walk from the right: find the latest point where diffs > threshold, then +1
    bad = diffs[diffs > threshold]
    if bad.empty:
        return int(trace["n"].iloc[0])
    last_bad_n = int(trace.loc[bad.index[-1], "n"])
    n_total = int(trace["n"].iloc[-1])
    return last_bad_n + 1 if last_bad_n < n_total else None


def _convergence_grid(metrics) -> go.Figure:
    n_cols = 3
    n_rows = (len(CONVERGENCE_METRICS) + n_cols - 1) // n_cols
    fig = make_subplots(
        rows=n_rows, cols=n_cols,
        subplot_titles=[label for _key, label, _t in CONVERGENCE_METRICS],
        horizontal_spacing=0.08, vertical_spacing=0.18,
    )

    for i, (key, _label, _t) in enumerate(CONVERGENCE_METRICS):
        row = i // n_cols + 1
        col = i % n_cols + 1
        trace = convergence_trace(metrics, key)

        fig.add_trace(go.Scatter(
            x=trace["n"], y=trace["p75"], mode="lines",
            line=dict(width=0), showlegend=False, hoverinfo="skip",
        ), row=row, col=col)
        fig.add_trace(go.Scatter(
            x=trace["n"], y=trace["p25"], mode="lines",
            line=dict(width=0), fill="tonexty", fillcolor=BAND_INNER,
            showlegend=False, hoverinfo="skip",
        ), row=row, col=col)
        fig.add_trace(go.Scatter(
            x=trace["n"], y=trace["median"], mode="lines",
            line=dict(color=ACCENT, width=2.4),
            name="Running median", showlegend=False,
            hovertemplate="N=%{x}<br>median %{y:.3f}<extra></extra>",
        ), row=row, col=col)

        # Final-value reference line
        final_v = trace["median"].iloc[-1]
        fig.add_hline(y=final_v, line_color="#4a5163", line_width=1, line_dash="dot",
                      row=row, col=col)

        fig.update_yaxes(title_text=None, row=row, col=col)
        if row == n_rows:
            fig.update_xaxes(title_text="N runs included", row=row, col=col)

    fig.update_layout(margin=dict(l=40, r=20, t=40, b=40))
    for ann in fig["layout"]["annotations"]:
        ann["font"] = dict(color=TEXT_DIM, size=11)
    return fig


def _sem_figure(metrics) -> go.Figure:
    fig = go.Figure()
    for i, (key, label, _t) in enumerate(CONVERGENCE_METRICS):
        trace = convergence_trace(metrics, key)
        # Normalise SEM by final mean magnitude so different metrics are comparable
        norm = (trace["sem"] / max(abs(trace["mean"].iloc[-1]), 1e-9)) * 100
        fig.add_trace(go.Scatter(
            x=trace["n"], y=norm, mode="lines",
            name=label,
            line=dict(width=2),
            hovertemplate=f"{label}<br>N=%{{x}}<br>SEM/|mean| = %{{y:.2f}}%<extra></extra>",
        ))

    fig.add_hline(y=1, line_color=WIN, line_width=1.2, line_dash="dash",
                  annotation_text="1% threshold",
                  annotation_position="top right",
                  annotation_font_color=WIN, annotation_font_size=11)
    fig.update_layout(
        xaxis_title="N runs included",
        yaxis_title="SEM / |mean| (%)  — log scale",
        yaxis_type="log",
        margin=dict(l=60, r=20, t=20, b=40),
        legend=dict(orientation="h", y=1.12),
    )
    return fig


def register_callbacks(app, store) -> None:
    pass
