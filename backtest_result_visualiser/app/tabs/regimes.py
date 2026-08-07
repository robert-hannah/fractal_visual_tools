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
from backtest_result_visualiser.app.components.formatting import (
    fmt_duration_minutes, fmt_money, fmt_number, fmt_pct, tone_for_value,
)
from backtest_result_visualiser.app.components.kpi_tile import kpi_grid, kpi_tile, panel_title
from backtest_result_visualiser.app.theme import (
    ACCENT, BENCHMARK, LOSS, TEXT_DIM, WIN,
)
from backtest_result_visualiser.core import DataStore
from backtest_result_visualiser.core.regime import (
    REGIME_BEAR, REGIME_BULL, REGIME_CHOP, REGIME_COLOURS, REGIME_ORDER,
    REGIME_UNKNOWN, per_regime_summary, regime_runs,
)


REGIME_INFO = (
    "**Regime classification (viewing lens only).** Days are classified by "
    "50- and 200-day SMAs of BTC close:\n\n"
    "* **Bull** — close > SMA-200 *and* SMA-50 > SMA-200\n"
    "* **Bear** — close < SMA-200 *and* SMA-50 < SMA-200\n"
    "* **Chop** — mixed signals (price crossing the SMAs, transitions)\n"
    "* **Unknown** — first ~200 days, SMAs not yet defined\n\n"
    "FRACTAL uses its **own** regime detection internally. This view is "
    "intentionally simple so it doesn't compete with that — it just tells "
    "you whether your strategy's edge depends on a specific market state."
)


def layout(store: DataStore, run_value) -> html.Div:
    is_all = run_value == "all" or run_value is None
    if is_all:
        trades_lab = store.trades_with_regime
        scope = f"All {len(store.run_ids)} runs"
    else:
        rid = int(run_value)
        trades_lab = store.trades_with_regime[store.trades_with_regime["run_id"] == rid]
        scope = f"Run {rid:03d}"

    summary = per_regime_summary(trades_lab)

    return html.Div([
        html.Div(style={"display": "flex", "alignItems": "center",
                        "marginBottom": "12px"},
                 children=[
                     panel_title(f"Per-regime performance — {scope}",
                                 info=REGIME_INFO),
                 ]),
        html.Div(className="panel", children=[
            panel_title("BTCUSD with 50/200-day SMAs and regime ribbon"),
            dcc.Graph(figure=_price_with_smas(store),
                      config={"displayModeBar": True,
                              "modeBarButtonsToRemove": ["lasso2d", "select2d"]},
                      style={"height": "440px"}),
        ]),
        html.Div(className="panel", children=[
            panel_title("Per-regime metric breakdown",
                        info=("Compare key stats across regimes. If the edge "
                              "disappears in one regime, the strategy depends "
                              "on a market state you can't guarantee will hold "
                              "when you deploy live.")),
            _regime_table(summary),
        ]),
        html.Div(className="row", children=[
            html.Div(className="col panel", children=[
                panel_title("Win rate by regime"),
                dcc.Graph(figure=_regime_bars(summary, "win_rate", "Win rate (%)"),
                          config={"displayModeBar": False},
                          style={"height": "320px"}),
            ]),
            html.Div(className="col panel", children=[
                panel_title("Avg P&L per trade by regime"),
                dcc.Graph(figure=_regime_bars(summary, "avg_result_value",
                                              "Avg P&L per trade ($)"),
                          config={"displayModeBar": False},
                          style={"height": "320px"}),
            ]),
            html.Div(className="col panel", children=[
                panel_title("Total P&L by regime"),
                dcc.Graph(figure=_regime_bars(summary, "total_result_value",
                                              "Total P&L ($)"),
                          config={"displayModeBar": False},
                          style={"height": "320px"}),
            ]),
        ]),
    ])


def _price_with_smas(store: DataStore) -> go.Figure:
    daily = store.daily_prices_with_smas
    runs = regime_runs(store.regime_series)

    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.04,
        row_heights=[0.85, 0.15],
        subplot_titles=("Price + SMAs", "Regime"),
    )

    fig.add_trace(go.Scatter(x=daily.index, y=daily["close"], mode="lines",
                             line=dict(color=BENCHMARK, width=1.2),
                             name="BTC close",
                             hovertemplate="%{x|%Y-%m-%d}<br>$%{y:,.0f}<extra></extra>"),
                  row=1, col=1)
    fig.add_trace(go.Scatter(x=daily.index, y=daily["sma_50"], mode="lines",
                             line=dict(color=ACCENT, width=1.4),
                             name="SMA-50",
                             hovertemplate="%{x|%Y-%m-%d}<br>SMA-50 $%{y:,.0f}<extra></extra>"),
                  row=1, col=1)
    fig.add_trace(go.Scatter(x=daily.index, y=daily["sma_200"], mode="lines",
                             line=dict(color=LOSS, width=1.6, dash="dash"),
                             name="SMA-200",
                             hovertemplate="%{x|%Y-%m-%d}<br>SMA-200 $%{y:,.0f}<extra></extra>"),
                  row=1, col=1)

    # Regime ribbon — one bar per run, height 1, colored by regime
    for _, r in runs.iterrows():
        fig.add_trace(go.Scatter(
            x=[r["start"], r["end"]],
            y=[1, 1],
            mode="lines",
            line=dict(color=REGIME_COLOURS[r["regime"]], width=22),
            name=r["regime"], showlegend=False,
            hovertemplate=(
                f"{r['regime']}<br>{r['start'].strftime('%Y-%m-%d')} → "
                f"{r['end'].strftime('%Y-%m-%d')}<br>{r['days']} days<extra></extra>"
            ),
        ), row=2, col=1)

    fig.update_yaxes(title_text="Price (USD)", row=1, col=1)
    fig.update_yaxes(visible=False, range=[0.5, 1.5], row=2, col=1)
    fig.update_xaxes(rangeslider=dict(visible=True, thickness=0.04), row=2, col=1)
    fig.update_layout(
        margin=dict(l=60, r=20, t=40, b=20),
        legend=dict(orientation="h", y=1.08),
    )
    for ann in fig["layout"]["annotations"]:
        ann["font"] = dict(color=TEXT_DIM, size=11)
    return fig


def _regime_table(summary) -> html.Div:
    rows = []
    header = html.Div(className="convergence-row",
                      style={"gridTemplateColumns": "120px 1fr 1fr 1fr 1fr 1fr",
                             "color": TEXT_DIM, "fontSize": "10px",
                             "textTransform": "uppercase", "letterSpacing": "1px",
                             "marginBottom": "8px", "fontWeight": "600"},
                      children=[
                          html.Span("Regime"),
                          html.Span("Trades"),
                          html.Span("Win rate"),
                          html.Span("Avg P&L $"),
                          html.Span("Total P&L $"),
                          html.Span("Avg hold"),
                      ])
    rows.append(header)
    for regime_name in REGIME_ORDER:
        if regime_name not in summary.index:
            continue
        r = summary.loc[regime_name]
        if r["trade_count"] == 0:
            continue
        rows.append(html.Div(className="convergence-row",
                             style={"gridTemplateColumns": "120px 1fr 1fr 1fr 1fr 1fr",
                                    "padding": "8px 0",
                                    "borderTop": "1px solid #2a3142",
                                    "fontFamily": "JetBrains Mono, monospace",
                                    "fontSize": "12px"},
                             children=[
                                 html.Span(regime_name, style={"color": REGIME_COLOURS[regime_name],
                                                                "fontWeight": "600"}),
                                 html.Span(f"{int(r['trade_count']):,}"),
                                 html.Span(f"{r['win_rate']:.1f}%",
                                           style={"color": WIN if r["win_rate"] > 50 else LOSS}),
                                 html.Span(f"${r['avg_result_value']:+.4f}",
                                           style={"color": WIN if r["avg_result_value"] > 0 else LOSS}),
                                 html.Span(f"${r['total_result_value']:+,.2f}",
                                           style={"color": WIN if r["total_result_value"] > 0 else LOSS}),
                                 html.Span(fmt_duration_minutes(r["avg_duration_minutes"])),
                             ]))
    return html.Div(rows)


def _regime_bars(summary, key: str, y_title: str) -> go.Figure:
    rows = summary.loc[summary["trade_count"] > 0]
    colors = [REGIME_COLOURS[r] for r in rows.index]

    fig = go.Figure(go.Bar(
        x=list(rows.index), y=rows[key].to_numpy(),
        marker_color=colors, marker_line_width=0,
        hovertemplate="%{x}<br>%{y:.4f}<extra></extra>",
    ))
    fig.add_hline(y=0, line_color="#4a5163", line_width=1)
    fig.update_layout(
        yaxis_title=y_title, xaxis_title=None,
        margin=dict(l=50, r=20, t=20, b=40),
        showlegend=False,
    )
    return fig


def register_callbacks(app, store) -> None:
    pass
