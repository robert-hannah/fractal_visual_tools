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
    ):
        super().__init__(
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc, bg_colour=GREEN
        )
        self.font = pygame.font.SysFont("verdana", int(self._width / 90))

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
        rows = 3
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

        # region Cursor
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
                surface, ACCENT,(self._x, mouse_y), (self._x + self._width * 1.015, mouse_y),1
            )

            # Draw value label
            label_text = f"1.23"
            label_surface = self.font.render(label_text, True, MED_BLUE)

            # Place a small filled background behind text (optional, for contrast)
            label_rect = label_surface.get_rect(midleft=(self._x + self._width * 1.015, mouse_y))
            pygame.draw.rect(surface, ACCENT, label_rect.inflate(self._width / 70, self._height / 20), border_radius=4)
            surface.blit(label_surface, label_rect),
        # endregion
