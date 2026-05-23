# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
from dash import dcc, html


def info_icon(text: str) -> html.Span:
    """Small ⓘ icon that reveals a tooltip on hover.

    `text` may contain markdown — rendered with dcc.Markdown so phrases like
    **higher = better** or _watch out for X_ keep their formatting.
    """
    return html.Span(className="with-tip", children=[
        html.Span("i", className="tip-icon", **{"aria-hidden": "true"}),
        html.Span(className="tip-text", children=dcc.Markdown(
            text,
            style={"margin": 0},
        )),
    ])
