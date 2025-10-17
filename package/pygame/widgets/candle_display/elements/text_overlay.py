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
from package.pygame.internal_types.data import Data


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

        self.font = pygame.font.SysFont("Impact", int(self._width / 50))
        self.ohlc = {"O": 100000, "H": 100000, "L": 100000, "C": 100000}
        # self.indicators = indicators
        self.pair = "BTC/USD"


    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = Data(),
            price_pixel_scale_factor: float = 0.0,
            price_pixel_offset: float = 0.0
    ):
        self.update_with_parent(*parent_size, *parent_position)

        x, y = self.get_position()

        # --- Draw pair + OHLC row ---
        ohlc_text = f"{self.pair}   O:{self.ohlc['O']}  H:{self.ohlc['H']}  L:{self.ohlc['L']}  C:{self.ohlc['C']}"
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
