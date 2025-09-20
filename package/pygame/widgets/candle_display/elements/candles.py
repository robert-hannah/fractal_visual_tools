# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FRACTAL LiveVisuals: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import pygame

# Local
from package.pygame.widgets.widget import Widget
from package.pygame.utilities.colours import *
from package.pygame.internal_types.candle import test_candle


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

    def draw(self, surface: pygame.Surface, parent_size: tuple[int, int], parent_position: tuple[int, int]):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)

        # Draw candle_display
        spacer = self._width / (32 * 6)
        x = self._x + spacer
        for candle in [test_candle(high=self._y + self._height, low=self._y) for _ in range(32)]:
            color = GREEN if candle.c >= candle.o else RED
            pygame.draw.line(surface, color, (x + 2.5 * spacer, candle.h), (x + 2.5 * spacer, candle.l), 1)
            pygame.draw.rect(surface, color, (x - 2, min(candle.o, candle.c), spacer * 5, abs(candle.c - candle.o)))
            x += spacer * 6
