# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from typing import Callable

# Package
import pygame

# Local
from real_time_visualiser.utilities.colours import *
from real_time_visualiser.widgets.widget import Widget


class FeatureButton(Widget):
    def __init__(
            self,
            parent_width: int,
            parent_height: int,
            x_start_perc: float,
            y_start_perc: float,
            width_perc: float,
            height_perc: float,
            name: str,
            callback: Callable,
            bg_colour: tuple[int, int, int] = DARK_GRAY,
            indicator_colour: tuple[int, int, int] = DARK_GRAY,
            is_active: bool = False
    ):
        super().__init__(
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc, bg_colour=bg_colour,
            border_radius=5
        )
        self.name = name
        self.callback = callback
        self.font = pygame.font.SysFont("verdana", int(self._width / 10))
        self.indicator_colour = indicator_colour
        self.is_active = is_active

    def on_click(self, event: pygame.event.Event):
        if self.get_rect().collidepoint(event.pos):
            self.callback(self.name)

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            **kwargs
    ):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)
        pygame.draw.rect(
            surface,
            color=self.bg_colour,
            rect=self.get_rect(),
            border_radius=self.border_radius
        )

        # --- Draw red square on the right ---
        widget_rect = self.get_rect()
        square_size = int(self._height * 0.6)
        square_padding = int(self._width * 0.075)  # pixels from right edge
        square_rect = pygame.Rect(
            widget_rect.right - square_padding - square_size,
            widget_rect.centery - square_size // 2,
            square_size,
            square_size
        )
        pygame.draw.rect(
            surface,
            self.indicator_colour if self.is_active else MED_GRAY,
            square_rect,
            border_radius=int(self._width * 0.02)
        )

        # Render the label surface
        label_surface = self.font.render(self.name, True, ACCENT)

        # Get both rects
        widget_rect = self.get_rect()
        label_rect = label_surface.get_rect(center=widget_rect.center)

        # Blit text centered inside the widget
        surface.blit(label_surface, label_rect)
