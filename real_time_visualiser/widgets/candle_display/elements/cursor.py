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


class Cursor(Widget):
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
        self.font = pygame.font.SysFont("verdana", int(self._width / 90))

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = Data(),
            price_to_pixel_calc: PriceToPixelCalc = None
    ):
        # Update widget geometry relative to parent
        self.update_with_parent(*parent_size, *parent_position)

        # Get mouse position
        mouse_x, mouse_y = pygame.mouse.get_pos()

        # Check if mouse is inside widget boundaries
        if (self._x <= mouse_x <= self._x + self._width and
            self._y <= mouse_y <= self._y + self._height):

            # Draw vertical line
            pygame.draw.line(
                surface, ACCENT,(mouse_x, self._y), (mouse_x, self._y + self._height), 1
            )

            # Draw horizontal line
            pygame.draw.line(
                surface, ACCENT,(self._x, mouse_y), (self._x + self._width, mouse_y),1
            )

            # Draw value label
            label_text = f"${price_to_pixel_calc.find_price_from_pixel(mouse_y):,.2f}"
            label_surface = self.font.render(label_text, True, MED_BLUE)

            # Place a small filled background behind text (optional, for contrast)
            label_rect = label_surface.get_rect(midleft=(self._x + self._width, mouse_y))
            pygame.draw.rect(surface, ACCENT, label_rect.inflate(self._width / 100, self._height / 80), border_radius=4)
            surface.blit(label_surface, label_rect),
