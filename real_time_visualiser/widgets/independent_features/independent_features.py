# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Agent Training Area: environment_1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------
import pygame

# Standard

# Package

# Local
from real_time_visualiser.widgets.widget import Widget
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.utilities.colours import *
from real_time_visualiser.widgets.independent_features.elements import *


class IndependentFeatures(Widget):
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
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc, bg_colour=WID_BG
        )

        current_width, current_height = self.get_size()

        self.single_feature_size = (3, 4, 90, 80)
        self.double_feature_size = [(3, 3, 90, 45), (3, 50, 90, 45)]

        self.children = [
            IndependentFeatureBase(current_width, current_height, *self.double_feature_size[0]),
            IndependentFeatureBase(current_width, current_height, *self.double_feature_size[1])
        ]

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = None,
            **kwargs
    ):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)
        pygame.draw.rect(
            surface,
            self.bg_colour,
            (self._x, self._y, self._width, self._height),
            border_radius=self.border_radius
        )

        for child in self.children:
            child.draw(
                surface, parent_size=self.get_size(), parent_position=self.get_position(), data=data
            )