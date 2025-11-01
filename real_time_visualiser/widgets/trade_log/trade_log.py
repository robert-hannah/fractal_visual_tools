# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import pygame

# Local
from real_time_visualiser.widgets.widget import Widget
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.utilities.colours import *


class TradeLog(Widget):
    def __init__(
            self,
            parent_width: int,
            parent_height: int,
            x_start_perc: float,
            y_start_perc: float,
            width_perc: float,
            height_perc: float,
    ):
        super().__init__(
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc, bg_colour=WID_BG
        )

        self.font_row = pygame.font.SysFont("verdana", int(self._width / 130))
        self.font_column_header = pygame.font.SysFont("verdana", int(self._width / 110), bold=True)
        self.font_title = pygame.font.SysFont("verdana", int(self._width / 80), bold=True)

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = None
    ):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)
        pygame.draw.rect(
            surface,
            self.bg_colour,
            (self._x, self._y, self._width, self._height),
            border_radius=self.border_radius
        )

        x, y = self.get_position()

        top_margin = self._width / 90
        left_margin = self._width / 80

        # # Title
        # ohlc_surface = self.font_title.render("Trade Log", True, WHITE)
        # surface.blit(ohlc_surface, (x + left_margin, y + top_margin))

        # Grid
        headers = ["Time", "Pair", "Amount", "Direction", "Entry Price", "Stop Loss", "Take Profit", "Status", "Result (%)", "Result (£)"]
        spacer = self._width / len(headers)
        for i, header in enumerate(headers):
            # Header
            ohlc_surface = self.font_column_header.render(header, True, WHITE)
            surface.blit(ohlc_surface, (x + left_margin + i * spacer, y + top_margin))

            # Rows
            for j in range(4):
                ohlc_surface = self.font_row.render("0.00", True, ACCENT)
                surface.blit(
                    ohlc_surface,
                    (
                        x + left_margin + i * spacer,
                        y + top_margin + (top_margin * 1.5 * (j + 1))
                    )
                )

        # Lines
        pygame.draw.line(
            surface,
            LIGHT_BLUE,
            (x + left_margin, y + top_margin * 2),
            (x + self._width - left_margin, y + top_margin * 2),
            1
        )

