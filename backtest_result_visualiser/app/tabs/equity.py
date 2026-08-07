# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import plotly.graph_objects as go
from dash import Input, Output, State, dcc, html
from plotly.subplots import make_subplots

# Local
from backtest_result_visualiser.app.components.kpi_tile import panel_title
from backtest_result_visualiser.app.metric_info import PANEL_INFO
from backtest_result_visualiser.app.theme import (
    ACCENT, BAND_INNER, BAND_OUTER, BENCHMARK, LOSS, TEXT_DIM,
)
from backtest_result_visualiser.core import DataStore


def layout(store: DataStore, run_value) -> html.Div:
    return html.Div([
        html.Div(className="panel", children=[
            html.Div(style={"display": "flex", "justifyContent": "space-between",
                            "alignItems": "center", "marginBottom": "10px"},
                     children=[
                         panel_title("Equity & drawdown across runs",
                                     info=PANEL_INFO["equity_drawdown"]),
                         dcc.RadioItems(
                             id="equity-view-mode",
                             options=[
                                 {"label": " Percentile bands", "value": "bands"},
                                 {"label": " All runs overlaid", "value": "overlay"},
                                 {"label": " Single run", "value": "single"},
                             ],
                             value="bands" if run_value == "all" else "single",
                             inline=True,
                             inputStyle={"marginLeft": "12px", "marginRight": "6px"},
                             style={"color": TEXT_DIM, "fontSize": "12px"},
                         ),
                     ]),
            dcc.Graph(
                id="equity-drawdown-chart",
                figure=_build_figure(store, run_value,
                                     "bands" if run_value == "all" else "single",
                                     highlighted=[]),
                config={"displayModeBar": True, "scrollZoom": True,
                        "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"]},
                style={"height": "640px"},
            ),
        ]),
    ])


def _build_figure(store: DataStore, run_value, mode: str, highlighted: list[int]) -> go.Figure:
    eq = store.equity_matrix
    dd = store.drawdown
    pct = store.equity_percentiles
    bh = store.buy_hold_curve
    highlighted_set = {int(r) for r in (highlighted or [])}

    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.04,
        row_heights=[0.7, 0.3],
        subplot_titles=("Equity", "Drawdown"),
    )

    if mode == "bands":
        fig.add_trace(go.Scatter(x=pct.index, y=pct["p95"], mode="lines",
                                 line=dict(width=0), showlegend=False, hoverinfo="skip"),
                      row=1, col=1)
        fig.add_trace(go.Scatter(x=pct.index, y=pct["p5"], mode="lines",
                                 line=dict(width=0), name="5–95%", fill="tonexty",
                                 fillcolor=BAND_OUTER, hoverinfo="skip"),
                      row=1, col=1)
        fig.add_trace(go.Scatter(x=pct.index, y=pct["p75"], mode="lines",
                                 line=dict(width=0), showlegend=False, hoverinfo="skip"),
                      row=1, col=1)
        fig.add_trace(go.Scatter(x=pct.index, y=pct["p25"], mode="lines",
                                 line=dict(width=0), name="25–75%", fill="tonexty",
                                 fillcolor=BAND_INNER, hoverinfo="skip"),
                      row=1, col=1)
        fig.add_trace(go.Scatter(x=pct.index, y=pct["p50"], mode="lines",
                                 line=dict(color=ACCENT, width=2.5),
                                 name="Median strategy",
                                 hovertemplate="%{x|%Y-%m-%d}<br>$%{y:,.0f}<extra></extra>"),
                      row=1, col=1)

        # Overlay highlighted runs on top of bands (so user can see selected runs in context)
        for rid in highlighted_set:
            if rid in eq.columns:
                fig.add_trace(go.Scatter(
                    x=eq.index, y=eq[rid], mode="lines",
                    line=dict(color="#ffd87a", width=1.6),
                    opacity=0.9,
                    name=f"Run {rid:03d}",
                    hovertemplate=f"Run {rid:03d}<br>%{{x|%Y-%m-%d}}<br>$%{{y:,.0f}}<extra></extra>",
                ), row=1, col=1)
                fig.add_trace(go.Scatter(
                    x=dd.index, y=dd[rid] * 100, mode="lines",
                    line=dict(color="#ffd87a", width=1.4),
                    opacity=0.9, showlegend=False,
                    hovertemplate=f"Run {rid:03d}<br>%{{x|%Y-%m-%d}}<br>%{{y:.2f}}%<extra></extra>",
                ), row=2, col=1)

        # Drawdown bands
        dd_pct = dd.quantile([0.05, 0.5, 0.95], axis=1).T
        fig.add_trace(go.Scatter(x=dd_pct.index, y=dd_pct[0.05] * 100, mode="lines",
                                 line=dict(width=0), showlegend=False, hoverinfo="skip"),
                      row=2, col=1)
        fig.add_trace(go.Scatter(x=dd_pct.index, y=dd_pct[0.95] * 100, mode="lines",
                                 line=dict(width=0), name="DD 5–95%", fill="tonexty",
                                 fillcolor="rgba(232,85,110,0.15)", hoverinfo="skip"),
                      row=2, col=1)
        fig.add_trace(go.Scatter(x=dd_pct.index, y=dd_pct[0.5] * 100, mode="lines",
                                 line=dict(color=LOSS, width=2), name="Median drawdown",
                                 hovertemplate="%{x|%Y-%m-%d}<br>%{y:.2f}%<extra></extra>"),
                      row=2, col=1)

    elif mode == "overlay":
        any_highlight = bool(highlighted_set)
        for run_id in eq.columns:
            is_hi = run_id in highlighted_set
            if any_highlight:
                eq_color = ACCENT if is_hi else "#3a4256"
                eq_opacity = 0.95 if is_hi else 0.10
                eq_width = 1.6 if is_hi else 0.5
                dd_color = LOSS if is_hi else "#3a4256"
                dd_opacity = 0.85 if is_hi else 0.10
                dd_width = 1.4 if is_hi else 0.5
            else:
                eq_color = ACCENT; eq_opacity = 0.18; eq_width = 0.6
                dd_color = LOSS;  dd_opacity = 0.15; dd_width = 0.6

            fig.add_trace(go.Scatter(
                x=eq.index, y=eq[run_id], mode="lines",
                line=dict(color=eq_color, width=eq_width),
                opacity=eq_opacity, name=f"Run {run_id:03d}", showlegend=False,
                hovertemplate=f"Run {run_id:03d}<br>%{{x|%Y-%m-%d}}<br>$%{{y:,.0f}}<extra></extra>",
            ), row=1, col=1)
            fig.add_trace(go.Scatter(
                x=dd.index, y=dd[run_id] * 100, mode="lines",
                line=dict(color=dd_color, width=dd_width),
                opacity=dd_opacity, showlegend=False, hoverinfo="skip",
            ), row=2, col=1)

    else:  # single
        if run_value == "all" or run_value is None:
            rid = eq.columns[0]
        else:
            rid = int(run_value)
        if rid in eq.columns:
            mtm_eq = store.mtm_equity_matrix
            mtm_dd = store.mtm_drawdown

            fig.add_trace(go.Scatter(x=eq.index, y=eq[rid], mode="lines",
                                     line=dict(color=ACCENT, width=2.5),
                                     name=f"Run {rid:03d} (closed)",
                                     hovertemplate="closed<br>%{x|%Y-%m-%d}<br>$%{y:,.0f}<extra></extra>"),
                          row=1, col=1)
            if rid in mtm_eq.columns:
                fig.add_trace(go.Scatter(x=mtm_eq.index, y=mtm_eq[rid], mode="lines",
                                         line=dict(color="#ffd87a", width=1.5, dash="dot"),
                                         name=f"Run {rid:03d} (MTM, incl. open)",
                                         opacity=0.85,
                                         hovertemplate="MTM<br>%{x|%Y-%m-%d}<br>$%{y:,.0f}<extra></extra>"),
                              row=1, col=1)

            # Drawdown panel: closed (solid) vs MTM (dotted)
            fig.add_trace(go.Scatter(x=dd.index, y=dd[rid] * 100, mode="lines",
                                     line=dict(color=LOSS, width=2),
                                     name="Closed-trade DD",
                                     fill="tozeroy", fillcolor="rgba(232,85,110,0.15)",
                                     hovertemplate="closed<br>%{x|%Y-%m-%d}<br>%{y:.2f}%<extra></extra>"),
                          row=2, col=1)
            if rid in mtm_dd.columns:
                fig.add_trace(go.Scatter(x=mtm_dd.index, y=mtm_dd[rid] * 100, mode="lines",
                                         line=dict(color="#ff8c66", width=1.5, dash="dot"),
                                         name="MTM DD",
                                         hovertemplate="MTM<br>%{x|%Y-%m-%d}<br>%{y:.2f}%<extra></extra>"),
                              row=2, col=1)

    fig.add_trace(go.Scatter(x=bh.index, y=bh.values, mode="lines",
                             line=dict(color=BENCHMARK, width=1.6, dash="dash"),
                             name="Buy & hold",
                             hovertemplate="%{x|%Y-%m-%d}<br>$%{y:,.0f}<extra></extra>"),
                  row=1, col=1)
    fig.add_hline(y=store.starting_balance, line_dash="dot",
                  line_color="#4a5163", line_width=1, row=1, col=1)

    fig.update_yaxes(title_text="Balance (USD)", row=1, col=1)
    fig.update_yaxes(title_text="Drawdown (%)", row=2, col=1)
    fig.update_xaxes(rangeslider_visible=False, row=2, col=1)
    fig.update_layout(
        hovermode="x unified",
        margin=dict(l=60, r=20, t=40, b=40),
    )
    for ann in fig["layout"]["annotations"]:
        ann["font"] = dict(color=TEXT_DIM, size=11)
    return fig


def register_callbacks(app, store: DataStore) -> None:
    @app.callback(
        Output("equity-drawdown-chart", "figure"),
        Input("equity-view-mode", "value"),
        Input("highlighted-runs", "data"),
        State("run-selector", "value"),
        prevent_initial_call=True,
    )
    def _update(mode, highlighted, run_value):
        return _build_figure(store, run_value, mode or "bands", highlighted or [])
