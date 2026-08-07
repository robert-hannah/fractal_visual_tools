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
from dash import Input, Output, State, dcc, html

# Local
from backtest_result_visualiser.app.components.formatting import (
    fmt_number, fmt_pct, tone_for_value,
)
from backtest_result_visualiser.app.components.kpi_tile import kpi_grid, kpi_tile, panel_title
from backtest_result_visualiser.app.metric_info import METRIC_INFO, PANEL_INFO
from backtest_result_visualiser.app.theme import (
    ACCENT, BENCHMARK, LOSS, TEXT_DIM, WIN,
)
from backtest_result_visualiser.core import DataStore
from backtest_result_visualiser.core.benchmark import buy_and_hold_return_pct
from backtest_result_visualiser.core.metrics import TRADING_DAYS_PER_YEAR
from backtest_result_visualiser.core.robustness import alpha_bootstrap_test


def layout(store: DataStore, run_value) -> html.Div:
    bh_return = buy_and_hold_return_pct(store.prices, store.backtest_start, store.backtest_end)

    is_all = run_value == "all" or run_value is None
    rid = store.run_ids[0] if is_all else int(run_value)

    strategy_returns = store.metrics["total_return_pct"]
    median_return = strategy_returns.median()
    pct_beat_bh = (strategy_returns > bh_return).mean() * 100

    info_ratio, beta, correlation = _alpha_stats(store, rid)

    # Bootstrap alpha test
    equity = store.run_equity(rid)
    strat_r = equity.pct_change().dropna()
    bh_r = store.buy_hold_curve.pct_change().dropna()
    alpha = alpha_bootstrap_test(strat_r, bh_r, n_bootstrap=3000)
    alpha_class = {"convincing": "ok", "suggestive": "warn", "no edge": "bad"}[alpha["verdict"]]
    alpha_banner = html.Div(className=f"health-banner {alpha_class}", children=[
        html.Span("⛬" if alpha["verdict"] == "convincing" else
                  "≈" if alpha["verdict"] == "suggestive" else "✕"),
        html.Span([
            html.B(f"Alpha test — {alpha['verdict'].title()}.  "),
            f"H0: strategy daily return ≤ buy-and-hold. "
            f"p = {alpha['p_value']:.3f}, mean daily excess = "
            f"{alpha['observed_mean_excess']*100:+.4f}%, "
            f"95% CI [{alpha['ci_low_95']*100:+.4f}%, {alpha['ci_high_95']*100:+.4f}%] "
            f"(n = {alpha['n_obs']} days, run {rid:03d}).",
        ]),
    ])

    return html.Div([
        alpha_banner,
        kpi_grid(
            kpi_tile("Median strategy return", fmt_pct(median_return, sign=True),
                     delta="across runs", tone=tone_for_value(median_return),
                     info=METRIC_INFO["total_return_pct"]),
            kpi_tile("Buy & hold return", fmt_pct(bh_return, sign=True),
                     delta="same window", tone=tone_for_value(bh_return),
                     info="Total return if you'd just bought BTC at the start "
                          "of the window and held to the end."),
            kpi_tile("Edge vs HODL", fmt_pct(median_return - bh_return, sign=True),
                     delta="median strategy − BH",
                     tone=tone_for_value(median_return - bh_return),
                     info=PANEL_INFO["edge_vs_hodl"]),
            kpi_tile("Runs beating HODL", f"{pct_beat_bh:.0f}%",
                     delta=f"of {len(store.run_ids)}",
                     tone="positive" if pct_beat_bh > 50 else "negative",
                     info=PANEL_INFO["runs_beating_hodl"]),
            kpi_tile("Information ratio", fmt_number(info_ratio, 2),
                     delta=f"run {rid:03d}",
                     tone="accent" if info_ratio > 0.5 else "default",
                     info=PANEL_INFO["info_ratio"]),
            kpi_tile("Beta to BTC", fmt_number(beta, 3),
                     delta=f"corr {correlation:+.2f}",
                     info=PANEL_INFO["beta"]),
        ),
        html.Div(className="panel", children=[
            panel_title(f"Excess return — run {rid:03d} minus buy & hold "
                        "(relative to start)",
                        info=PANEL_INFO["benchmark_excess"]),
            dcc.Graph(figure=_excess_return_figure(store, rid),
                      config={"displayModeBar": False},
                      style={"height": "380px"}),
        ]),
        html.Div(className="row", children=[
            html.Div(className="col panel", children=[
                panel_title("Rolling 30-day Sharpe (strategy vs BH)",
                            info=PANEL_INFO["benchmark_rolling_sharpe"]),
                dcc.Graph(figure=_rolling_sharpe_figure(store, rid),
                          config={"displayModeBar": False},
                          style={"height": "340px"}),
            ]),
            html.Div(className="col panel", children=[
                panel_title("Per-run final return vs buy & hold",
                            info=PANEL_INFO["benchmark_per_run"]),
                dcc.Graph(id="benchmark-per-run-bar",
                          figure=_per_run_bar_figure(store, bh_return, highlighted=[]),
                          config={"displayModeBar": False},
                          style={"height": "340px"}),
            ]),
        ]),
    ])


def _alpha_stats(store: DataStore, run_id: int) -> tuple[float, float, float]:
    equity = store.run_equity(run_id)
    bh = store.buy_hold_curve
    common = equity.index.intersection(bh.index)
    if len(common) < 5:
        return 0.0, 0.0, 0.0
    strat_r = equity.loc[common].pct_change().dropna()
    bh_r = bh.loc[common].pct_change().dropna()
    aligned = pd.concat([strat_r, bh_r], axis=1, join="inner").dropna()
    if len(aligned) < 5:
        return 0.0, 0.0, 0.0
    s = aligned.iloc[:, 0]
    b = aligned.iloc[:, 1]
    excess = s - b
    info_ratio = (
        excess.mean() / excess.std() * np.sqrt(TRADING_DAYS_PER_YEAR)
        if excess.std() else 0.0
    )
    var_b = b.var()
    beta = float(np.cov(s, b)[0, 1] / var_b) if var_b else 0.0
    correlation = float(s.corr(b)) if len(s) > 1 else 0.0
    return float(info_ratio), beta, correlation


def _excess_return_figure(store: DataStore, run_id: int) -> go.Figure:
    equity = store.run_equity(run_id)
    bh = store.buy_hold_curve
    common = equity.index.intersection(bh.index)
    strat = equity.loc[common] / store.starting_balance * 100 - 100
    hodl = bh.loc[common] / store.starting_balance * 100 - 100
    excess = strat - hodl

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=excess.index, y=excess.values, mode="lines",
        line=dict(color=ACCENT, width=2.4),
        name="Excess return (pp)",
        fill="tozeroy", fillcolor="rgba(245,165,36,0.10)",
        hovertemplate="%{x|%Y-%m-%d}<br>%{y:+.2f} pp<extra></extra>",
    ))
    fig.add_hline(y=0, line_color="#4a5163", line_width=1)
    fig.update_layout(
        yaxis_title="Strategy − Buy & Hold (percentage points)",
        margin=dict(l=60, r=20, t=20, b=40),
    )
    return fig


def _rolling_sharpe_figure(store: DataStore, run_id: int) -> go.Figure:
    equity = store.run_equity(run_id)
    bh = store.buy_hold_curve
    common = equity.index.intersection(bh.index)
    strat_r = equity.loc[common].pct_change()
    bh_r = bh.loc[common].pct_change()
    window = 30
    strat_sharpe = (
        strat_r.rolling(window).mean() / strat_r.rolling(window).std()
        * np.sqrt(TRADING_DAYS_PER_YEAR)
    )
    bh_sharpe = (
        bh_r.rolling(window).mean() / bh_r.rolling(window).std()
        * np.sqrt(TRADING_DAYS_PER_YEAR)
    )

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=strat_sharpe.index, y=strat_sharpe.values, mode="lines",
                             line=dict(color=ACCENT, width=2), name="Strategy",
                             hovertemplate="%{x|%Y-%m-%d}<br>Sharpe %{y:.2f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=bh_sharpe.index, y=bh_sharpe.values, mode="lines",
                             line=dict(color=BENCHMARK, width=2, dash="dash"), name="Buy & hold",
                             hovertemplate="%{x|%Y-%m-%d}<br>Sharpe %{y:.2f}<extra></extra>"))
    fig.add_hline(y=0, line_color="#4a5163", line_width=1)
    fig.update_layout(
        yaxis_title=f"{window}-day rolling Sharpe",
        margin=dict(l=50, r=20, t=20, b=40),
        legend=dict(orientation="h", y=1.1),
    )
    return fig


def _per_run_bar_figure(store: DataStore, bh_return: float, highlighted: list[int]) -> go.Figure:
    metrics = store.metrics
    sorted_returns = metrics["total_return_pct"].sort_values()
    highlighted_set = {int(r) for r in (highlighted or [])}

    colors = []
    opacities = []
    line_colors = []
    line_widths = []
    for rid, v in sorted_returns.items():
        is_hi = rid in highlighted_set
        base_color = WIN if v > bh_return else LOSS
        colors.append(base_color)
        if highlighted_set:
            opacities.append(1.0 if is_hi else 0.18)
            line_colors.append(ACCENT if is_hi else base_color)
            line_widths.append(2 if is_hi else 0)
        else:
            opacities.append(0.9)
            line_colors.append(base_color)
            line_widths.append(0)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=[f"#{rid:03d}" for rid in sorted_returns.index],
        y=sorted_returns.values,
        marker=dict(
            color=colors,
            opacity=opacities,
            line=dict(color=line_colors, width=line_widths),
        ),
        hovertemplate="Run %{x}<br>Return %{y:+.2f}%<extra></extra>",
    ))
    fig.add_hline(y=bh_return, line_color=BENCHMARK, line_width=2, line_dash="dash",
                  annotation_text=f"Buy & hold {bh_return:+.2f}%",
                  annotation_position="top right",
                  annotation_font_color=BENCHMARK, annotation_font_size=11)
    fig.update_layout(
        xaxis_title=None, yaxis_title="Total return (%)",
        margin=dict(l=50, r=20, t=20, b=40),
        showlegend=False,
        xaxis=dict(showticklabels=False),
    )
    return fig


def register_callbacks(app, store: DataStore) -> None:
    @app.callback(
        Output("benchmark-per-run-bar", "figure"),
        Input("highlighted-runs", "data"),
        prevent_initial_call=True,
    )
    def _update_per_run(highlighted):
        bh_return = buy_and_hold_return_pct(store.prices, store.backtest_start, store.backtest_end)
        return _per_run_bar_figure(store, bh_return, highlighted or [])
