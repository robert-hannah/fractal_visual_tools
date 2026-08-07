# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
from dash import html

# Local
from backtest_result_visualiser.app.components.info_icon import info_icon


def kpi_tile(
    label: str,
    value: str,
    delta: str | None = None,
    tone: str = "default",         # "default" | "positive" | "negative" | "accent"
    tile_id: str | dict | None = None,
    clickable: bool = False,
    info: str | None = None,
    variance_ratio: float | None = None,    # σ/|median| — when high, colour the delta line
) -> html.Div:
    """A single KPI tile. Used in dense rows across the dashboard.

    `variance_ratio` controls a subtle warning on the delta line:
      - < 0.30 → no styling
      - 0.30 – 0.50 → amber
      - > 0.50 → red
    Set on tiles that show aggregate medians, to surface cross-run instability.
    """
    classes = ["kpi-tile"]
    if clickable:
        classes.append("clickable")

    value_classes = ["value"]
    if tone in ("positive", "negative", "accent"):
        value_classes.append(tone)

    label_children = [label]
    if info:
        label_children.append(info_icon(info))

    children = [
        html.Div(label_children, className="label",
                 style={"display": "flex", "alignItems": "center"}),
        html.Div(value, className=" ".join(value_classes)),
    ]
    if delta:
        delta_classes = ["delta"]
        if variance_ratio is not None:
            if variance_ratio > 0.50:
                delta_classes.append("variance-bad")
            elif variance_ratio > 0.30:
                delta_classes.append("variance-warn")
        children.append(html.Div(delta, className=" ".join(delta_classes)))

    props = dict(className=" ".join(classes), children=children)
    if tile_id is not None:
        props["id"] = tile_id
    return html.Div(**props)


def kpi_grid(*tiles) -> html.Div:
    """Flow-layout row of KPI tiles that wrap to multiple lines on narrow screens."""
    return html.Div(list(tiles), className="kpi-grid")


def panel_title(text: str, info: str | None = None) -> html.Div:
    """Standard panel title with optional info-icon next to it."""
    children = [text]
    if info:
        children.append(info_icon(info))
    return html.Div(children, className="panel-title",
                    style={"display": "flex", "alignItems": "center"})
