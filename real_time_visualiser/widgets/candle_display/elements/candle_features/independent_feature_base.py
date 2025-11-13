# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from abc import ABC

# Package
import pygame

# Local
from real_time_visualiser.widgets.widget import Widget
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.widgets.candle_display.price_to_pixel_calc import PriceToPixelCalc
from real_time_visualiser.utilities.colours import *


class IndependentFeatureBase(Widget, ABC):
    def __init__(
            self,
            parent_width: int,
            parent_height: int,
            x_start_perc: float,
            y_start_perc: float,
            width_perc: float,
            height_perc: float,
            # This is an important index, it will tell specific indicator what independent indictor to fetch.
            # This works as indicators are stored alphabetically. Data class will return either MACD or RSI. Just works
            feature_index: int
    ):
        super().__init__(
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc, bg_colour=GREEN
        )
        self.feature_index = feature_index

    def draw_independent_feature_base(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int],
            data: Data = Data(),
            price_to_pixel_calc: PriceToPixelCalc = None,
            **kwargs
    ):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)

        rect = self.get_rect()

        # region Grid
        rows = 4
        cols = 9
        thin = 1
        thick = 2

        cell_width = rect.width / cols
        cell_height = rect.height / rows

        # --- Draw horizontal lines ---
        for i in range(rows + 1):
            y = rect.top + i * cell_height
            width = 0 if i in (0, rows) else thin
            pygame.draw.line(surface, MED_BLUE, (rect.left, y), (rect.right, y), width)

        # --- Draw vertical lines ---
        for j in range(1, cols + 1):  # start at 1 to skip the left edge
            x = rect.left + j * cell_width
            width = thick if j == cols else thin
            pygame.draw.line(surface, MED_BLUE, (x, rect.top), (x, rect.bottom), width)

        # --- Draw thick top, bottom, and right borders ---
        pygame.draw.line(surface, LIGHT_BLUE, (rect.left, rect.top), (rect.right, rect.top), thick)  # top
        pygame.draw.line(surface, LIGHT_BLUE, (rect.left, rect.bottom), (rect.right, rect.bottom), thick)  # bottom
        pygame.draw.line(surface, LIGHT_BLUE, (rect.right, rect.top), (rect.right, rect.bottom), thick)  # right

        # endregion
