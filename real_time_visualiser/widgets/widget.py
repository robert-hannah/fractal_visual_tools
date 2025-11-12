# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from abc import ABC, abstractmethod

# Package
import pygame

# Local
from real_time_visualiser.utilities.colours import *


class Widget(ABC):
    def __init__(
            self,
            parent_width: int,
            parent_height: int,
            x_start_perc: float,
            y_start_perc: float,
            width_perc: float,
            height_perc: float,
            bg_colour: tuple[int, int, int] = GREEN,
            border_radius: int = 6
    ):
        self.x_start_perc = x_start_perc / 100
        self.y_start_perc = y_start_perc / 100
        self.width_perc = width_perc / 100
        self.height_perc = height_perc / 100
        self.bg_colour = bg_colour
        self.border_radius = border_radius

        self._x = int(parent_width * self.x_start_perc)
        self._y = int(parent_height * self.y_start_perc)
        self._width = int(parent_width * self.width_perc)
        self._height = int(parent_height * self.height_perc)

    def update_with_parent(self, parent_width: int, parent_height: int, parent_x: int = 0, parent_y: int = 0):
        self._x = int(parent_width * self.x_start_perc) + parent_x
        self._y = int(parent_height * self.y_start_perc) + parent_y
        self._width = int(parent_width * self.width_perc)
        self._height = int(parent_height * self.height_perc)

    def get_size(self) -> tuple[int, int]:
        return self._width, self._height

    def get_rect(self) -> pygame.Rect:
        return pygame.Rect(self._x, self._y, self._width, self._height)

    def get_position(self) -> tuple[int, int]:
        return self._x, self._y

    def on_click(self, pos):
        pass

    def on_hover(self, pos):
        pass

    @abstractmethod
    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int],
            **kwargs
    ):
        self.update_with_parent(*parent_size, *parent_position)
        pygame.draw.rect(
            surface,
            self.bg_colour,
            (self._x, self._y, self._width, self._height),
            border_radius=self.border_radius
        )
