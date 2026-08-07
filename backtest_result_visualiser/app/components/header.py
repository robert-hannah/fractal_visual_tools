# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
from dash import dcc, html, get_asset_url

# Local
from backtest_result_visualiser.core import DataStore


def build_header(store: DataStore) -> html.Div:
    span_days = (store.backtest_end - store.backtest_start).total_seconds() / 86400
    span = (
        f"BTCUSD · {store.backtest_start.strftime('%Y-%m-%d')} → "
        f"{store.backtest_end.strftime('%Y-%m-%d')} · "
        f"{span_days:.0f} days · {len(store.run_ids)} runs"
    )

    run_options = [{"label": "All runs (aggregated)", "value": "all"}] + [
        {"label": f"Run {rid:03d}", "value": rid} for rid in store.run_ids
    ]

    return html.Div(
        className="app-header",
        children=[
            html.Img(src=get_asset_url("FRACTAL_logo.png"), alt="FRACTAL"),
            html.Div("FRACTAL · Backtest Result Visualiser", className="title"),
            html.Div(span, className="subtitle"),
            html.Div(className="spacer"),
            html.Div(
                className="run-selector",
                children=dcc.Dropdown(
                    id="run-selector",
                    options=run_options,
                    value="all",
                    clearable=False,
                    searchable=True,
                    style={"backgroundColor": "var(--panel)"},
                ),
            ),
        ],
    )
