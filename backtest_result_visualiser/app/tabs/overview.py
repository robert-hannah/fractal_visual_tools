# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import numpy as np
import plotly.graph_objects as go
from dash import dcc, html

# Local
from backtest_result_visualiser.app.components.formatting import (
    fmt_money, fmt_number, fmt_pct, tone_for_value,
)
from backtest_result_visualiser.app.components.kpi_tile import kpi_grid, kpi_tile, panel_title
from backtest_result_visualiser.app.metric_info import METRIC_INFO, PANEL_INFO
from backtest_result_visualiser.app.theme import (
    ACCENT, BAND_INNER, BAND_OUTER, BENCHMARK, LOSS, WIN, TEXT_DIM,
)
from backtest_result_visualiser.core import DataStore
from backtest_result_visualiser.core.aggregates import convergence_summary
from backtest_result_visualiser.core.benchmark import buy_and_hold_return_pct


def layout(store: DataStore, run_value) -> html.Div:
    metrics = store.metrics
    is_all = run_value == "all" or run_value is None

    if is_all:
        total_return = metrics["total_return_pct"].median()
        sharpe = metrics["sharpe"].median()
        max_dd = metrics["max_drawdown_pct"].median()
        win_rate = metrics["win_rate"].median()
        trade_count = metrics["total_trades"].median()
        scope_label = "MEDIAN ACROSS RUNS"
    else:
        rid = int(run_value)
        total_return = metrics.loc[rid, "total_return_pct"]
        sharpe = metrics.loc[rid, "sharpe"]
        max_dd = metrics.loc[rid, "max_drawdown_pct"]
        win_rate = metrics.loc[rid, "win_rate"]
        trade_count = metrics.loc[rid, "total_trades"]
        scope_label = f"RUN {rid:03d}"

    bh_return = buy_and_hold_return_pct(store.prices, store.backtest_start, store.backtest_end)
    edge = total_return - bh_return
    conv = convergence_summary(metrics)

    return html.Div([
        html.Div(scope_label, className="panel-title",
                 style={"marginBottom": "8px", "color": TEXT_DIM}),
        kpi_grid(
            kpi_tile("Total Return", fmt_pct(total_return, sign=True),
                     delta=f"vs HODL: {fmt_pct(edge, sign=True)}",
                     tone=tone_for_value(total_return),
                     info=METRIC_INFO["total_return_pct"]),
            kpi_tile("Sharpe Ratio", fmt_number(sharpe, 2),
                     delta="annualised",
                     tone="accent" if sharpe > 1 else "default",
                     info=METRIC_INFO["sharpe"]),
            kpi_tile("Max Drawdown", fmt_pct(max_dd),
                     delta="trough from peak",
                     tone=tone_for_value(max_dd),
                     info=METRIC_INFO["max_drawdown_pct"]),
            kpi_tile("Win Rate", fmt_pct(win_rate, 1),
                     delta=f"{fmt_number(trade_count, 0)} trades",
                     info=METRIC_INFO["win_rate"]),
            kpi_tile("Trade Count", fmt_number(trade_count, 0),
                     delta="closed positions",
                     info=METRIC_INFO["total_trades"]),
            kpi_tile("Buy & Hold", fmt_pct(bh_return, sign=True),
                     delta="same window",
                     tone=tone_for_value(bh_return),
                     info="Total return if you'd bought BTC at the start of "
                          "the window and held to the end. The strategy's "
                          "benchmark — anything below this is destroying value "
                          "vs just holding."),
        ),

        # Convergence widget — sits above the main equity/verdict row
        html.Div(className="panel", children=_convergence_panel(conv)),

        html.Div(className="row", children=[
            html.Div(className="col panel", children=[
                panel_title("Equity curve — strategy vs buy & hold",
                            info=PANEL_INFO["overview_equity"]),
                dcc.Graph(
                    id="overview-equity-chart",
                    figure=_equity_figure(store, run_value),
                    config={"displayModeBar": False},
                    style={"height": "440px"},
                ),
            ]),
            html.Div(className="col-narrow panel", children=_verdict_panel(store, run_value)),
        ]),
    ])


def _convergence_panel(conv: dict) -> list:
    score_class = conv["verdict_class"]
    rows = []
    for r in conv["per_metric"]:
        rows.append(html.Div(className="convergence-row", children=[
            html.Span(r["label"], className="name"),
            html.Div(className="bar-bg", children=[
                html.Div(className="bar-fill",
                         style={"width": f"{r['score_pct']:.0f}%"}),
            ]),
            html.Span(f"{r['score_pct']:.0f}%", className="pct"),
        ]))

    return [
        html.Div(style={"display": "flex", "alignItems": "center", "marginBottom": "12px"},
                 children=[
                     panel_title(f"Monte Carlo convergence after {conv['n_runs']} runs",
                                 info=PANEL_INFO["overview_convergence"]),
                 ]),
        html.Div(className="convergence-widget", children=[
            html.Div(className="convergence-score", children=[
                html.Div(children=[
                    html.Span(f"{conv['overall_pct']:.0f}", className=f"number {score_class}"),
                    html.Span("%", className="pct-sign"),
                ]),
                html.Div("convergence score", className="label"),
                html.Div(conv["verdict"], className=f"verdict-status {score_class}",
                         style={"marginTop": "8px"}),
            ]),
            html.Div(className="convergence-metrics", children=rows),
        ]),
        html.Div(_convergence_explainer(conv),
                 style={"color": TEXT_DIM, "fontSize": "11px",
                        "marginTop": "12px", "lineHeight": "1.5"}),
    ]


def _convergence_explainer(conv: dict) -> str:
    overall = conv["overall_pct"]
    if overall >= 80:
        return (
            f"All headline metrics have settled within tight bounds — running "
            f"more Monte Carlo iterations would change the medians by very little. "
            f"You can trust the numbers as estimates of the strategy's true behaviour."
        )
    if overall >= 50:
        return (
            f"Most headline metrics are stable but at least one is still moving. "
            f"Running another batch of ~50 iterations would likely tighten things up. "
            f"Treat current medians as provisional."
        )
    return (
        f"Headline metrics are still drifting noticeably across runs — single-run "
        f"results are unreliable. Strongly recommend doubling the number of "
        f"Monte Carlo iterations before drawing conclusions."
    )


def _equity_figure(store: DataStore, run_value) -> go.Figure:
    fig = go.Figure()
    pct = store.equity_percentiles
    bh = store.buy_hold_curve

    if run_value == "all" or run_value is None:
        fig.add_trace(go.Scatter(x=pct.index, y=pct["p95"], mode="lines",
                                 line=dict(width=0), name="95th",
                                 hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scatter(x=pct.index, y=pct["p5"], mode="lines",
                                 line=dict(width=0), name="5–95th pctile",
                                 fill="tonexty", fillcolor=BAND_OUTER, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=pct.index, y=pct["p75"], mode="lines",
                                 line=dict(width=0), name="75th",
                                 hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scatter(x=pct.index, y=pct["p25"], mode="lines",
                                 line=dict(width=0), name="25–75th pctile",
                                 fill="tonexty", fillcolor=BAND_INNER, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=pct.index, y=pct["p50"], mode="lines",
                                 line=dict(color=ACCENT, width=2.5),
                                 name="Strategy (median)",
                                 hovertemplate="%{x|%Y-%m-%d}<br>$%{y:,.0f}<extra></extra>"))
    else:
        rid = int(run_value)
        equity = store.run_equity(rid)
        fig.add_trace(go.Scatter(x=equity.index, y=equity.values, mode="lines",
                                 line=dict(color=ACCENT, width=2.5),
                                 name=f"Run {rid:03d}",
                                 hovertemplate="%{x|%Y-%m-%d}<br>$%{y:,.0f}<extra></extra>"))

    fig.add_trace(go.Scatter(x=bh.index, y=bh.values, mode="lines",
                             line=dict(color=BENCHMARK, width=1.8, dash="dash"),
                             name="Buy & hold",
                             hovertemplate="%{x|%Y-%m-%d}<br>$%{y:,.0f}<extra></extra>"))
    fig.add_hline(y=store.starting_balance, line_dash="dot",
                  line_color="#4a5163", line_width=1,
                  annotation_text="start", annotation_position="top left",
                  annotation_font_color=TEXT_DIM, annotation_font_size=10)
    fig.update_layout(
        hovermode="x unified",
        yaxis_title="Balance (USD)",
        xaxis_title=None,
        margin=dict(l=60, r=20, t=10, b=40),
    )
    return fig


def _verdict_panel(store: DataStore, run_value) -> list:
    metrics = store.metrics
    is_all = run_value == "all" or run_value is None

    if is_all:
        win_rate = metrics["win_rate"].median()
        loss_rate = metrics["loss_rate"].median()
        profit_factor = metrics["profit_factor"].replace([np.inf, -np.inf], np.nan).median()
    else:
        rid = int(run_value)
        win_rate = metrics.loc[rid, "win_rate"]
        loss_rate = metrics.loc[rid, "loss_rate"]
        profit_factor = metrics.loc[rid, "profit_factor"]

    sharpe_std = metrics["sharpe"].std()
    sharpe_mean = metrics["sharpe"].mean()
    final_bal_std_pct = metrics["final_balance"].std() / metrics["final_balance"].mean() * 100

    donut = go.Figure(go.Pie(
        labels=["Wins", "Losses"],
        values=[win_rate, loss_rate],
        hole=0.7,
        marker=dict(colors=[WIN, LOSS], line=dict(color="#1a1f2b", width=2)),
        textinfo="none",
        hovertemplate="%{label}: %{value:.1f}%<extra></extra>",
        sort=False,
    ))
    donut.update_layout(
        showlegend=False,
        margin=dict(l=10, r=10, t=10, b=10),
        height=180,
        annotations=[dict(
            text=f"<b>{win_rate:.1f}%</b><br><span style='color:{TEXT_DIM};font-size:10px'>WIN RATE</span>",
            x=0.5, y=0.5, showarrow=False, font=dict(size=18, color="#e6ecf3"),
        )],
    )

    return [
        panel_title("Verdict", info=PANEL_INFO["overview_verdict"]),
        dcc.Graph(figure=donut, config={"displayModeBar": False}),
        html.Div(style={"display": "flex", "justifyContent": "space-between",
                        "marginTop": "16px", "color": TEXT_DIM, "fontSize": "11px",
                        "textTransform": "uppercase", "letterSpacing": "1px"},
                 children=[html.Span("Profit factor"), html.Span("Sharpe σ across runs")]),
        html.Div(style={"display": "flex", "justifyContent": "space-between",
                        "fontFamily": "JetBrains Mono, monospace", "fontSize": "20px",
                        "marginTop": "6px"},
                 children=[
                     html.Span(fmt_number(profit_factor, 2),
                               style={"color": ACCENT if profit_factor > 1 else LOSS}),
                     html.Span(f"±{sharpe_std:.2f}", style={"color": "#e6ecf3"}),
                 ]),
        html.Div(f"mean Sharpe {sharpe_mean:.2f} · final balance σ {final_bal_std_pct:.1f}%",
                 style={"color": "#5b6377", "fontSize": "10px", "marginTop": "10px",
                        "fontFamily": "JetBrains Mono, monospace"}),
    ]


def register_callbacks(app, store) -> None:
    pass
