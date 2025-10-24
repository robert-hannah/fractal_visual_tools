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
from real_time_visualiser.internal_types.timescale import Timescale


class TimescaleButton(Widget):
    def __init__(
            self,
            parent_width: int,
            parent_height: int,
            x_start_perc: float,
            y_start_perc: float,
            width_perc: float,
            height_perc: float,
            timescale: Timescale,
            callback: Callable,
            bg_colour: tuple[int, int, int] = DARK_GRAY
    ):
        super().__init__(
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc, bg_colour=bg_colour,
            border_radius=5
        )
        self.active = False
        self.timescale = timescale
        self.callback = callback
        self.font = pygame.font.SysFont("verdana", int(self._width / 3))

    def on_click(self, event: pygame.event.Event):
        if self.get_rect().collidepoint(event.pos):
            self.callback(self.timescale)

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

        # Render the label surface
        label_surface = self.font.render(self.timescale.name, True, WHITE)

        # Get both rects
        widget_rect = self.get_rect()
        label_rect = label_surface.get_rect(center=widget_rect.center)

        # Blit text centered inside the widget
        surface.blit(label_surface, label_rect)
