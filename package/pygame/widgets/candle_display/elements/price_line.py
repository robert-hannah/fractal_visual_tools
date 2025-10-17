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


class PriceLine(Widget):
    def __init__(
            self,
            parent_width: int,
            parent_height: int,
            x_start_perc: float,
            y_start_perc: float,
            width_perc: float,
            height_perc: float,
            value: float = 100000.0
    ):
        super().__init__(
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc
        )
        self.font = pygame.font.SysFont("Impact", int(self._width / 70))
        self.value = value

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
        w, h = self.get_size()
        center_y = y + h // 2 + 4

        # --- Draw horizontal line ---
        pygame.draw.line(surface, GREEN, (x, center_y), (x + w, center_y), 2)

        # --- Draw value label on right ---
        label_text = f"${self.value:,.2f}"
        label_surface = self.font.render(label_text, True, WHITE)

        # Place a small filled background behind text (optional, for contrast)
        label_rect = label_surface.get_rect(midleft=(x + w, center_y))
        pygame.draw.rect(surface, GREEN, label_rect.inflate(self._height / 80, self._width / 80), border_radius=4)
        surface.blit(label_surface, label_rect),
