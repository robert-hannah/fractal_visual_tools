# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from copy import deepcopy
from datetime import datetime

# Package
import pygame
from numpy import abs

# Local
from real_time_visualiser.widgets.widget import Widget
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.widgets.candle_display.price_to_pixel_calc import PriceToPixelCalc
from real_time_visualiser.utilities.colours import *


class Grid(Widget):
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
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc, border_radius=0
        )
        self.rows = 10
        self.cols = 9
        self.line_colour = MED_BLUE
        self.line_width = 1
        self.font = pygame.font.SysFont("verdana", int(self._width / 90))

        # self.prices = prices if prices else [100000] * self.rows
        # self.times = [["15:31:01", "21.01.25"] for _ in range(self.cols)]

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = Data(),
            price_to_pixel_calc: PriceToPixelCalc = None
    ):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)

        # Compute spacing
        row_height = self._height / self.rows
        col_width = self._width / self.cols

        # Grab candles to get times
        candles = deepcopy(data.get_candles_for_selected_timescale())
        # candles.reverse()  # TODO: Maybe temporary?

        # --- Horizontal lines + price labels ---
        for i in range(1, self.rows):
            y = int(self._y + i * row_height)

            # Line
            pygame.draw.line(
                surface, self.line_colour,
                (self._x, y), (self._x + self._width, y), self.line_width
            )

            # Price label (align right edge)
            if i < self.rows:
                label_text = f"${price_to_pixel_calc.find_price_from_pixel(y):,.0f}"
                label_surface = self.font.render(label_text, True, WHITE)
                label_rect = label_surface.get_rect(midleft=(self._x + self._width + self._width / 80, y))
                surface.blit(label_surface, label_rect)

        # --- Vertical lines + time labels ---
        for j in range(1, self.cols):
            x = int(self._x + j * col_width)

            # Line
            pygame.draw.line(
                surface, self.line_colour,
                (x, self._y), (x, self._y + self._height), self.line_width
            )

            # Time label (align bottom edge)
            if j < self.cols:
                # Get and format time
                index = abs(j - 8) * 4
                candle_time_s = datetime.fromtimestamp(candles[index].timestamp_ms / 1000)
                formatted_time = [candle_time_s.strftime("%H:%M"), candle_time_s.strftime("%d.%m.%y")]
                # Print both items above each other
                for k, line in enumerate(formatted_time):
                    label_surface = self.font.render(line, True, WHITE)
                    label_rect = label_surface.get_rect(
                        midtop=(x, self._y + self._height + self._height * 0.01 + k * self._width * 0.01)
                    )
                    surface.blit(label_surface, label_rect)

        # Borders
        pygame.draw.line(
            surface, LIGHT_BLUE,
            (self._x + self._width, self._y),
            (self._x + self._width, self._y + self._height),
            self.line_width * 2
        )
        pygame.draw.line(
            surface, LIGHT_BLUE,
            (self._x, self._y + self._height),
            (self._x + self._width, self._y + self._height),
            self.line_width * 2
        )
