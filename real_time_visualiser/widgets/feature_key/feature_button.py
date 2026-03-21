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
from real_time_visualiser.widgets.widget import Widget
from real_time_visualiser.utilities import *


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
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc,
            bg_colour=bg_colour, border_radius=5
        )
        self.name             = name
        self.callback         = callback
        self.indicator_colour = indicator_colour
        self.is_active        = is_active
        self.font             = get_font(self._height * 0.38)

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
        self.update_with_parent(*parent_size, *parent_position)

        widget_rect = self.get_rect()

        # Background — slightly brighter when active
        bg = self.bg_colour
        if self.is_active:
            bg = tuple(min(255, c + 18) for c in self.bg_colour)
        pygame.draw.rect(surface, bg, widget_rect, border_radius=self.border_radius)

        # Left-side vertical bar indicator
        bar_w   = max(3, int(self._width * 0.025))
        bar_h   = int(self._height * 0.55)
        bar_x   = widget_rect.left
        bar_y   = widget_rect.centery - bar_h // 2
        bar_col = self.indicator_colour if self.is_active else (60, 65, 75)
        pygame.draw.rect(
            surface, bar_col,
            pygame.Rect(bar_x, bar_y, bar_w, bar_h),
            border_radius=bar_w,
        )

        # Label — full WHITE when active, dimmed when inactive
        label_col = WHITE if self.is_active else (110, 118, 130)
        label     = self.font.render(self.name, True, label_col)
        label_x   = widget_rect.left + bar_w + int(self._width * 0.06)
        label_y   = widget_rect.centery - label.get_height() // 2
        surface.blit(label, (label_x, label_y))
