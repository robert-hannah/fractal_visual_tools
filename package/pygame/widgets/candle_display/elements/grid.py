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


class Grid(Widget):
    def __init__(
            self,
            parent_width: int,
            parent_height: int,
            x_start_perc: float,
            y_start_perc: float,
            width_perc: float,
            height_perc: float,
            prices = None,
            times = None
    ):
        super().__init__(
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc, border_radius=0
        )
        self.rows = len(prices) if prices else 10
        self.cols = len(times) if times else 8
        self.line_colour = MED_BLUE
        self.line_width = 1
        self.font = pygame.font.SysFont("Impact", int(self._width / 70))

        self.prices = prices if prices else [100000] * self.rows
        self.times = [["15:31:01", "21.01.25"] for _ in range(self.cols)]

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = Data(),
            price_pixel_scale_factor: float = 0.0,
            price_pixel_offset: float = 0.0
    ):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)

        # Compute spacing
        row_height = self._height / self.rows
        col_width = self._width / self.cols

        # --- Horizontal lines + price labels ---
        for i in range(1, self.rows):
            y = int(self._y + i * row_height)

            # Line
            pygame.draw.line(
                surface, self.line_colour,
                (self._x, y), (self._x + self._width, y), self.line_width
            )

            # Price label (align right edge)
            if i < len(self.prices):
                label_text = f"${self.prices[i]:,.2f}"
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
            if j < len(self.times):
                for k, line in enumerate(self.times[j]):
                    label_surface = self.font.render(line, True, WHITE)
                    label_rect = label_surface.get_rect(midtop=(x, self._y + self._height + 5 + k * 16))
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