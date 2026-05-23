# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from pathlib import Path

# Package
import dash
from dash import Input, Output, State, dcc, html, no_update

# Local
from backtest_result_visualiser.app.components.header import build_header
from backtest_result_visualiser.app.tabs import (
    benchmark as benchmark_tab,
    convergence as convergence_tab,
    distributions as distributions_tab,
    equity as equity_tab,
    metrics as metrics_tab,
    overview as overview_tab,
    regimes as regimes_tab,
    robustness as robustness_tab,
    timeline as timeline_tab,
)
from backtest_result_visualiser.app.theme import register_plotly_template
from backtest_result_visualiser.core import get_store

ASSETS_DIR = Path(__file__).resolve().parent / "assets"

TABS = [
    ("overview", "Overview", overview_tab),
    ("equity", "Equity & Drawdown", equity_tab),
    ("metrics", "Trade Metrics", metrics_tab),
    ("timeline", "Trade Timeline", timeline_tab),
    ("distributions", "Distributions", distributions_tab),
    ("regimes", "Regimes", regimes_tab),
    ("benchmark", "vs Buy & Hold", benchmark_tab),
    ("robustness", "Robustness", robustness_tab),
    ("convergence", "Convergence", convergence_tab),
]


def create_app() -> dash.Dash:
    register_plotly_template()
    store = get_store()
    # Warm up the heavy caches so the first tab render is instant
    _ = store.equity_matrix
    _ = store.metrics
    _ = store.buy_hold_curve

    app = dash.Dash(
        __name__,
        title="FRACTAL · Backtest Result Visualiser",
        assets_folder=str(ASSETS_DIR),
        suppress_callback_exceptions=True,
        update_title=None,
    )

    app.layout = html.Div([
        # Persistent UI state — survives tab switches
        dcc.Store(id="active-tab", data="overview"),
        dcc.Store(id="highlighted-runs", data=[]),
        dcc.Store(id="current-dist-metric", data=None),
        dcc.Store(id="current-dist-bin", data=None),

        build_header(store),

        # Highlight strip — hidden until something is highlighted
        html.Div(
            id="highlight-strip", className="highlight-strip",
            children=[
                html.Span(className="dot"),
                html.Span(id="highlight-summary", className="summary"),
                html.Button("Clear", id="highlight-clear-btn", className="clear-btn"),
            ],
        ),

        html.Div(
            className="tab-bar",
            children=[
                html.Div(label, id={"type": "tab-button", "id": key}, className="tab")
                for key, label, _ in TABS
            ],
        ),
        html.Div(id="tab-content", className="tab-content"),
    ])

    _register_callbacks(app, store)
    return app


def _register_callbacks(app: dash.Dash, store) -> None:
    # Tab activation: clicking a tab updates the active-tab store
    @app.callback(
        Output("active-tab", "data"),
        [Input({"type": "tab-button", "id": key}, "n_clicks") for key, _, _ in TABS],
        prevent_initial_call=True,
    )
    def _switch_tab(*_clicks):
        triggered = dash.callback_context.triggered_id
        if triggered and isinstance(triggered, dict):
            return triggered.get("id", "overview")
        return no_update

    # Active-tab visual highlight
    @app.callback(
        Output({"type": "tab-button", "id": dash.ALL}, "className"),
        Input("active-tab", "data"),
    )
    def _highlight_tab(active):
        return [
            "tab active" if key == active else "tab"
            for key, _, _ in TABS
        ]

    # Render tab content for the active tab. Run-selector changes also re-render.
    @app.callback(
        Output("tab-content", "children"),
        Input("active-tab", "data"),
        Input("run-selector", "value"),
    )
    def _render_tab(active, run_value):
        tab_map = {key: mod for key, _, mod in TABS}
        module = tab_map.get(active, overview_tab)
        return module.layout(store, run_value)

    # Show/hide highlight strip and update its summary text
    @app.callback(
        Output("highlight-strip", "className"),
        Output("highlight-summary", "children"),
        Input("highlighted-runs", "data"),
    )
    def _highlight_strip(highlighted):
        if not highlighted:
            return "highlight-strip", ""
        n = len(highlighted)
        sample = ", ".join(f"#{rid:03d}" for rid in highlighted[:8])
        if n > 8:
            sample += f", … (+{n - 8} more)"
        return (
            "highlight-strip active",
            [html.B(f"{n} run{'s' if n != 1 else ''} highlighted"),
             html.Span(f"  ·  {sample}", style={"marginLeft": "8px"})],
        )

    # Clear button resets every part of the highlight state
    @app.callback(
        Output("highlighted-runs", "data", allow_duplicate=True),
        Output("current-dist-bin", "data", allow_duplicate=True),
        Input("highlight-clear-btn", "n_clicks"),
        prevent_initial_call=True,
    )
    def _clear_highlight(n_clicks):
        if not n_clicks:
            return no_update, no_update
        return [], None

    # Each tab module registers its own callbacks once
    for _, _, module in TABS:
        if hasattr(module, "register_callbacks"):
            module.register_callbacks(app, store)


if __name__ == "__main__":
    create_app().run(debug=False, host="127.0.0.1", port=8050)
