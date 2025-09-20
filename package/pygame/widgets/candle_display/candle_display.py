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
from package.pygame.widgets.widget import Widget
from package.pygame.utilities.colours import *
from package.pygame.widgets.candle_display.elements import *
from package.pygame.internal_types.data import Data


class CandleDisplay(Widget):
    def __init__(
            self,
            data: Data,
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
        candle_data, features = data.get_data_for_selected_timescale()
        price_low, price_high = data.find_price_value_range()

        current_width, current_height = self.get_size()
        self.children: list[Widget] = [
            Grid(current_width, current_height, 3, 4, 90, 90),
            Candles(current_width, current_height, 3, 14, 77, 68),
            Indicators(current_width, current_height, 3, 14, 77, 68),
            Cursor(current_width, current_height, 3, 4, 91, 90),
            PriceLine(current_width, current_height, 3, 4, 91, 90),
            TextOverlay(current_width, current_height, 3, 3, 90, 90)
        ]

    def draw(self, surface: pygame.Surface, parent_size: tuple[int, int], parent_position: tuple[int, int] = (0, 0)):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)
        pygame.draw.rect(
            surface,
            self.bg_colour,
            (self._x, self._y, self._width, self._height),
            border_radius=self.border_radius
        )

        # TODO: Update children

        # Draw children
        for child in self.children:
            child.draw(surface, self.get_size(), self.get_position())
