# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from math import floor
from copy import deepcopy
# from datetime import datetime

# Package
import pygame

# Local
from package.pygame.widgets.widget import Widget
from package.pygame.utilities.colours import *
from package.pygame.internal_types.data import Data
from package.pygame.widgets.candle_display.price_to_pixel_calc import PriceToPixelCalc


class TextOverlay(Widget):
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

        self.font = pygame.font.SysFont("verdana", int(self._width / 55))
        # self.indicators = indicators
        self.pair = "BTC/USD"


    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = Data(),
            price_to_pixel_calc: PriceToPixelCalc = None
    ):
        self.update_with_parent(*parent_size, *parent_position)

        candle_width_plus_spacer = (self._width / (32 * 6)) * 6
        mouse_x, mouse_y = pygame.mouse.get_pos()
        x, y = self.get_position()

        candle_index = floor((mouse_x - self._x) / candle_width_plus_spacer)
        if 0 <= candle_index <= 31:
            candles = deepcopy(data.get_candles_for_selected_timescale())
            candles.reverse()  # TODO: Maybe temporary?
            candle = candles[candle_index]

            # candle_time_s = datetime.fromtimestamp(candle.timestamp_ms / 1000)
            # formatted_time = [candle_time_s.strftime("%H:%M:%S"), candle_time_s.strftime("%d.%m.%y")]

            # --- Draw pair + OHLC row ---
            ohlc_text = (f"{self.pair}   "
                         f"Open: ${candle.o:,.2f}  "
                         f"High: ${candle.h:,.2f}  "
                         f"Low: ${candle.l:,.2f}  "
                         f"Close: ${candle.c:,.2f}"
                         # f"Time: {formatted_time}"
                         )

        else:
            # --- Draw pair ---
            ohlc_text = f"{self.pair}"
        ohlc_surface = self.font.render(ohlc_text, True, ACCENT)
        surface.blit(ohlc_surface, (x, y))

        # --- Draw indicators key ---
        # offset_y = y + 30  # a bit below the OHLC row
        # for name, color in self.indicators.items():
        #     # Draw colour square
        #     pygame.draw.rect(surface, color, (x + 5, offset_y, 12, 12))
        #     # Draw indicator name
        #     ind_surface = self.font.render(name, True, (255, 255, 255))
        #     surface.blit(ind_surface, (x + 25, offset_y - 2))
        #     offset_y += 20
