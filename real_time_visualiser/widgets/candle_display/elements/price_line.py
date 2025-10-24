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
from real_time_visualiser.widgets.candle_display.price_to_pixel_calc import PriceToPixelCalc
from real_time_visualiser.utilities.colours import *


class PriceLine(Widget):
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
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc
        )
        self.font = pygame.font.SysFont("verdana", int(self._width / 90))

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = Data(),
            price_to_pixel_calc: PriceToPixelCalc = None
    ):
        self.update_with_parent(*parent_size, *parent_position)

        x, y = self.get_position()
        w, h = self.get_size()

        price = data.get_candles_for_selected_timescale()[0].c
        y = price_to_pixel_calc.find_pixel_from_price(price)

        # --- Draw horizontal line ---
        pygame.draw.line(surface, CYAN, (x, y), (x + w, y), 2)

        # --- Draw value label on right ---
        label_text = f"${price:,.2f}"
        label_surface = self.font.render(label_text, True, DARK_GRAY)

        # Place a small filled background behind text (optional, for contrast)
        label_rect = label_surface.get_rect(midleft=(x + w, y))
        pygame.draw.rect(surface, CYAN, label_rect.inflate(self._height / 80, self._width / 80), border_radius=4)
        surface.blit(label_surface, label_rect)
