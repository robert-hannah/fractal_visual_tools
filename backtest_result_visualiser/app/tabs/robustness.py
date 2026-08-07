# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard
from functools import lru_cache

# Package
import numpy as np
import plotly.graph_objects as go
from dash import dcc, html

# Local
from backtest_result_visualiser.app.components.formatting import fmt_number, fmt_pct
from backtest_result_visualiser.app.components.kpi_tile import kpi_grid, kpi_tile, panel_title
from backtest_result_visualiser.app.theme import (
    ACCENT, BENCHMARK, LOSS, TEXT_DIM, WIN,
)
from backtest_result_visualiser.core import DataStore
from backtest_result_visualiser.core.robustness import (
    alpha_bootstrap_test, gini_coefficient, lorenz_curve,
    null_distribution, top_n_pct_contribution,
)


_NULL_SAMPLES = 200
_BOOTSTRAP_SAMPLES = 5000

VERDICT_CLASS = {
    "convincing": "ok",
    "suggestive": "warn",
    "no edge": "bad",
}


def layout(store: DataStore, run_value) -> html.Div:
    is_all = run_value == "all" or run_value is None
    rid = store.run_ids[0] if is_all else int(run_value)
    run_trades = store.run_trades(rid)

    # Bootstrap the null distribution & alpha test on demand — they're not
    # cheap, so each tab render computes once per run.
    null_df = _cached_null_distribution(rid, store)
    alpha = _cached_alpha_test(rid, store)

    real_sharpe = store.metrics.loc[rid, "sharpe"]
    real_return = store.metrics.loc[rid, "total_return_pct"]

    null_sharpe_p95 = float(np.percentile(null_df["sharpe"], 95))
    pct_null_above_real = float((null_df["sharpe"] >= real_sharpe).mean() * 100)

    # Concentration on the same run
    values = run_trades["result_value"].to_numpy()
    gini = gini_coefficient(values)
    top5 = top_n_pct_contribution(values, 0.05) * 100
    top1 = top_n_pct_contribution(values, 0.01) * 100

    return html.Div([
        html.Div(f"Robustness tests — focus run: {rid:03d}",
                 style={"color": TEXT_DIM, "fontSize": "11px", "marginBottom": "12px",
                        "letterSpacing": "1px", "textTransform": "uppercase"}),
        kpi_grid(
            kpi_tile("Strategy Sharpe", fmt_number(real_sharpe, 2),
                     delta=f"run {rid:03d}", tone="accent" if real_sharpe > 1 else "default",
                     info="The strategy's daily-based Sharpe ratio for this run."),
            kpi_tile("Null 95th-pctile Sharpe",
                     fmt_number(null_sharpe_p95, 2),
                     delta=f"from {_NULL_SAMPLES} random-entry baselines",
                     tone="default",
                     info="Highest Sharpe achieved by a random-entry strategy with "
                          "the same trade count and durations. If your strategy's "
                          "Sharpe isn't comfortably above this, the edge could be luck."),
            kpi_tile("% of nulls beating strategy",
                     f"{pct_null_above_real:.1f}%",
                     delta="lower = stronger edge",
                     tone="positive" if pct_null_above_real < 5 else
                           ("negative" if pct_null_above_real > 20 else "default"),
                     info="Empirical p-value: probability a random-entry strategy "
                          "matches or beats yours. **< 5%** is convincing; **> 20%** "
                          "suggests no real skill."),
            kpi_tile("Alpha vs HODL verdict",
                     alpha["verdict"].title(),
                     delta=f"p={alpha['p_value']:.3f}, 95% CI [{alpha['ci_low_95']:+.4f}, {alpha['ci_high_95']:+.4f}]",
                     tone={"convincing": "positive", "suggestive": "accent",
                           "no edge": "negative"}[alpha["verdict"]],
                     info="Bootstrap p-value for H0: the strategy's daily return is "
                          "no better than buy-and-hold's. CI is on the mean daily "
                          "excess return."),
            kpi_tile("Gini (concentration)", fmt_number(gini, 3),
                     delta="0 = even · 1 = single trade",
                     tone="negative" if gini > 0.85 else
                           ("accent" if gini > 0.65 else "default"),
                     info="Gini coefficient over |trade P&L|. **0.5–0.7** is normal. "
                          "**> 0.85** means the result depends on a tiny handful of "
                          "trades — fragile."),
            kpi_tile("Top 5% trades' share", f"{top5:.1f}%",
                     delta=f"Top 1%: {top1:.1f}%",
                     tone="negative" if top5 > 70 else
                           ("accent" if top5 > 50 else "default"),
                     info="What % of total |P&L| comes from the most extreme 5% of "
                          "trades. If too high, missing them in live (slippage, "
                          "outages) would crater the strategy."),
        ),
        html.Div(className="row", children=[
            html.Div(className="col panel", children=[
                panel_title("Strategy Sharpe vs random-null distribution",
                            info="Histogram of Sharpe ratios achieved by random-entry "
                                 "baselines. Your strategy's Sharpe (orange line) should "
                                 "be in the right tail. If it's inside the bulk of the "
                                 "distribution, the edge isn't real."),
                dcc.Graph(figure=_null_histogram(null_df, real_sharpe),
                          config={"displayModeBar": False},
                          style={"height": "360px"}),
            ]),
            html.Div(className="col panel", children=[
                panel_title("Strategy return vs random-null distribution",
                            info="Same idea, but for total return %. Confirms whether "
                                 "the strategy's *return* is statistically distinguishable "
                                 "from a random null."),
                dcc.Graph(figure=_null_return_histogram(null_df, real_return),
                          config={"displayModeBar": False},
                          style={"height": "360px"}),
            ]),
        ]),
        html.Div(className="panel", children=[
            panel_title("Trade-PnL concentration (Lorenz curve)",
                        info="Cumulative share of |P&L| against cumulative share of "
                             "trades. The straight dashed line is perfect equality "
                             "(every trade contributes equally). The further the curve "
                             "bows away from it, the more concentrated the strategy is "
                             "in a few big trades — and the more fragile."),
            dcc.Graph(figure=_lorenz_figure(values, gini),
                      config={"displayModeBar": False},
                      style={"height": "400px"}),
        ]),
        html.Div(className="panel", children=[
            panel_title("Top-N trade impact: equity curve with top-N% trades removed",
                        info="If removing the top N% of |P&L| trades flattens the equity "
                             "curve, the strategy's edge is concentrated in a few outliers "
                             "and you should expect production to underperform when those "
                             "trades aren't captured."),
            dcc.Graph(figure=_top_n_removed_figure(store, rid),
                      config={"displayModeBar": False},
                      style={"height": "380px"}),
        ]),
    ])


# ---------------------------------------------------------------- caching

_null_cache: dict[int, "pd.DataFrame"] = {}
_alpha_cache: dict[int, dict] = {}


def _cached_null_distribution(run_id: int, store: DataStore):
    if run_id not in _null_cache:
        run_trades = store.run_trades(run_id)
        _null_cache[run_id] = null_distribution(
            run_trades, store.prices, n_samples=_NULL_SAMPLES,
            starting_balance=store.starting_balance,
        )
    return _null_cache[run_id]


def _cached_alpha_test(run_id: int, store: DataStore):
    if run_id not in _alpha_cache:
        equity = store.run_equity(run_id)
        bh = store.buy_hold_curve
        strat_r = equity.pct_change().dropna()
        bh_r = bh.pct_change().dropna()
        _alpha_cache[run_id] = alpha_bootstrap_test(
            strat_r, bh_r, n_bootstrap=_BOOTSTRAP_SAMPLES,
        )
    return _alpha_cache[run_id]


# ---------------------------------------------------------------- figures


def _null_histogram(null_df, real_sharpe: float) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=null_df["sharpe"], nbinsx=30,
        marker_color=TEXT_DIM, opacity=0.7,
        name="Random-null Sharpe",
        hovertemplate="%{x:.2f}<br>%{y} samples<extra></extra>",
    ))
    fig.add_vline(x=real_sharpe, line_color=ACCENT, line_width=3,
                  annotation_text=f"Strategy {real_sharpe:.2f}",
                  annotation_position="top right",
                  annotation_font_color=ACCENT, annotation_font_size=12)
    p95 = float(np.percentile(null_df["sharpe"], 95))
    fig.add_vline(x=p95, line_color=LOSS, line_width=1, line_dash="dash",
                  annotation_text=f"Null 95th: {p95:.2f}",
                  annotation_position="top left",
                  annotation_font_color=LOSS, annotation_font_size=10)
    fig.update_layout(
        xaxis_title="Sharpe ratio", yaxis_title="Random baselines",
        margin=dict(l=50, r=20, t=20, b=40),
        showlegend=False,
    )
    return fig


def _null_return_histogram(null_df, real_return: float) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=null_df["total_return_pct"], nbinsx=30,
        marker_color=TEXT_DIM, opacity=0.7,
        hovertemplate="%{x:.2f}%<br>%{y} samples<extra></extra>",
    ))
    fig.add_vline(x=real_return, line_color=ACCENT, line_width=3,
                  annotation_text=f"Strategy {real_return:+.2f}%",
                  annotation_position="top right",
                  annotation_font_color=ACCENT, annotation_font_size=12)
    p95 = float(np.percentile(null_df["total_return_pct"], 95))
    fig.add_vline(x=p95, line_color=LOSS, line_width=1, line_dash="dash",
                  annotation_text=f"Null 95th: {p95:+.2f}%",
                  annotation_position="top left",
                  annotation_font_color=LOSS, annotation_font_size=10)
    fig.update_layout(
        xaxis_title="Total return (%)", yaxis_title="Random baselines",
        margin=dict(l=50, r=20, t=20, b=40),
        showlegend=False,
    )
    return fig


def _lorenz_figure(values, gini: float) -> go.Figure:
    cum_t, cum_p = lorenz_curve(values)
    fig = go.Figure()
    # Equality line
    fig.add_trace(go.Scatter(
        x=[0, 1], y=[0, 1], mode="lines",
        line=dict(color=TEXT_DIM, width=1, dash="dash"),
        name="Equality (no concentration)",
        hoverinfo="skip",
    ))
    # Lorenz curve
    fig.add_trace(go.Scatter(
        x=cum_t, y=cum_p, mode="lines",
        line=dict(color=ACCENT, width=2.5),
        name=f"Lorenz curve (Gini {gini:.3f})",
        fill="tonexty", fillcolor="rgba(245,165,36,0.10)",
        hovertemplate="Bottom %{x:.1%} of trades<br>contribute %{y:.1%} of |P&L|<extra></extra>",
    ))
    fig.update_layout(
        xaxis_title="Cumulative share of trades (sorted by |P&L|)",
        yaxis_title="Cumulative share of |P&L|",
        xaxis=dict(range=[0, 1], tickformat=".0%"),
        yaxis=dict(range=[0, 1], tickformat=".0%"),
        margin=dict(l=60, r=20, t=20, b=50),
        legend=dict(orientation="h", y=1.1),
    )
    return fig


def _top_n_removed_figure(store: DataStore, run_id: int) -> go.Figure:
    rt = store.run_trades(run_id).sort_values("close_time")
    pnl = rt["result_value"].to_numpy()
    abs_pnl = np.abs(pnl)
    starting_balance = store.starting_balance

    # Sort indices by |pnl| descending
    sorted_idx = np.argsort(-abs_pnl)
    pcts_to_drop = [0.0, 0.01, 0.05, 0.10]
    fig = go.Figure()
    close_times = rt["close_time"].to_numpy()
    for pct in pcts_to_drop:
        n_drop = int(np.ceil(len(pnl) * pct))
        mask = np.ones(len(pnl), dtype=bool)
        if n_drop > 0:
            mask[sorted_idx[:n_drop]] = False
        eq = np.cumsum(pnl * mask) + starting_balance
        label = "All trades" if pct == 0 else f"Top {pct*100:.0f}% removed"
        color = ACCENT if pct == 0 else (
            "#ffd87a" if pct == 0.01 else
            ("rgba(245,165,36,0.55)" if pct == 0.05 else LOSS)
        )
        fig.add_trace(go.Scatter(
            x=close_times, y=eq, mode="lines",
            line=dict(color=color, width=2 if pct == 0 else 1.6),
            name=label,
            hovertemplate=f"{label}<br>%{{x|%Y-%m-%d}}<br>$%{{y:,.0f}}<extra></extra>",
        ))
    fig.add_hline(y=starting_balance, line_dash="dot", line_color="#4a5163",
                  line_width=1)
    fig.update_layout(
        yaxis_title="Balance (USD)",
        margin=dict(l=60, r=20, t=20, b=40),
        legend=dict(orientation="h", y=1.1),
    )
    return fig


def register_callbacks(app, store) -> None:
    pass
