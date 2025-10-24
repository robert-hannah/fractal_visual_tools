# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from copy import deepcopy

# Package
import pygame

# Local
from real_time_visualiser.widgets.widget import Widget
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.widgets.candle_display.price_to_pixel_calc import PriceToPixelCalc
from real_time_visualiser.utilities.colours import *


class Candles(Widget):
    def __init__(
            self,
            parent_width: int,
            parent_height: int,
            x_start_perc: float,
            y_start_perc: float,
            width_perc: float,
            height_perc: float
    ):
        super().__init__(
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc
        )

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int],
            data: Data = Data(),
            price_to_pixel_calc: PriceToPixelCalc = None
    ):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)

        # Draw candle_display
        candles = deepcopy(data.get_candles_for_selected_timescale())
        candles.reverse()  # Make sure we draw the latest candle last (far right)
        spacer = self._width / (32 * 6.06)
        x = self._x + spacer

        for candle in candles:
            # Get candle colour before we fuck with the prices
            color = GREEN if candle.c >= candle.o else RED

            # Scale for screen
            candle.o = price_to_pixel_calc.find_pixel_from_price(candle.o)
            candle.h = price_to_pixel_calc.find_pixel_from_price(candle.h)
            candle.l = price_to_pixel_calc.find_pixel_from_price(candle.l)
            candle.c = price_to_pixel_calc.find_pixel_from_price(candle.c)

            # Draw candle
            pygame.draw.line(surface, color, (x + 2.25 * spacer, candle.h), (x + 2.25 * spacer, candle.l), 1)
            pygame.draw.rect(surface, color, (x, min(candle.o, candle.c), spacer * 5, abs(candle.c - candle.o)))
            x += spacer * 6
