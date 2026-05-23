# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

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
) -> html.Div:
    """A single KPI tile. Used in dense rows across the dashboard."""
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
        children.append(html.Div(delta, className="delta"))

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
