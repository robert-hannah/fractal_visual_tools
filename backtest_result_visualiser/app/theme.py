# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import plotly.graph_objects as go
import plotly.io as pio


# Palette
BG = "#0e1117"
PANEL = "#1a1f2b"
PANEL_HI = "#222a39"
DIVIDER = "#2a3142"
TEXT = "#e6ecf3"
TEXT_DIM = "#8a93a6"
TEXT_MUTED = "#5b6377"

# Accents (colourblind-aware: orange-teal pair, soft red/green)
ACCENT = "#f5a524"                       # FRACTAL amber
ACCENT_SOFT = "rgba(245,165,36,0.33)"
BENCHMARK = "#22c5d6"                    # teal — buy & hold
BENCHMARK_SOFT = "rgba(34,197,214,0.33)"
WIN = "#3fb27f"                          # muted green
LOSS = "#e8556e"                         # muted red
LONG = "#7d8cff"                         # periwinkle
SHORT = "#ff8c66"                        # coral

BAND_INNER = "rgba(245,165,36,0.20)"     # 25–75 fan
BAND_OUTER = "rgba(245,165,36,0.10)"     # 5–95 fan


def register_plotly_template() -> None:
    """Register and activate the FRACTAL plotly template."""
    template = go.layout.Template()
    template.layout = go.Layout(
        font=dict(family="Inter, system-ui, sans-serif", size=13, color=TEXT),
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        colorway=[ACCENT, BENCHMARK, LONG, SHORT, WIN, LOSS, "#9b6dff", "#f5d524"],
        xaxis=dict(
            gridcolor=DIVIDER,
            zerolinecolor=DIVIDER,
            linecolor=DIVIDER,
            tickcolor=DIVIDER,
            tickfont=dict(color=TEXT_DIM, size=11),
            title=dict(font=dict(color=TEXT_DIM, size=12)),
        ),
        yaxis=dict(
            gridcolor=DIVIDER,
            zerolinecolor=DIVIDER,
            linecolor=DIVIDER,
            tickcolor=DIVIDER,
            tickfont=dict(color=TEXT_DIM, size=11),
            title=dict(font=dict(color=TEXT_DIM, size=12)),
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=TEXT_DIM, size=11),
            orientation="h",
            y=-0.15,
        ),
        hoverlabel=dict(
            bgcolor=PANEL_HI,
            bordercolor=ACCENT,
            font=dict(family="JetBrains Mono, monospace", color=TEXT, size=12),
        ),
        margin=dict(l=50, r=30, t=40, b=50),
        transition=dict(duration=500, easing="cubic-in-out"),
    )
    pio.templates["fractal"] = template
    pio.templates.default = "fractal"
