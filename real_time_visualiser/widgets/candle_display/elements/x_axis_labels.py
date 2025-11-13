# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Agent Training Area: environment_1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from datetime import datetime
from copy import deepcopy

# Package
import pygame
from numpy import abs

# Local
from real_time_visualiser.widgets.widget import Widget
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.utilities.colours import *


class XAxisLabels(Widget):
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
        self.cols = 9
        self.font = pygame.font.SysFont("verdana", int(self._width / 90))
        self.text_colour = WHITE

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = Data(),
            **kwargs
    ):
        self.update_with_parent(*parent_size, *parent_position)

        col_width = self._width / self.cols
        candles = deepcopy(data.get_candles_for_selected_timescale())

        # --- Time labels ---
        for j in range(1, self.cols):
            x = int(self._x + j * col_width)
            index = abs(j - 8) * 4
            if index < len(candles):
                candle_time_s = datetime.fromtimestamp(candles[index].timestamp_ms / 1000)
                formatted_time = [candle_time_s.strftime("%H:%M"), candle_time_s.strftime("%d.%m.%y")]
                for k, line in enumerate(formatted_time):
                    label_surface = self.font.render(line, True, self.text_colour)
                    label_rect = label_surface.get_rect(
                        midtop=(x, self._y + self._height * 1.015 + k * self._width * 0.01)
                    )
                    surface.blit(label_surface, label_rect)
