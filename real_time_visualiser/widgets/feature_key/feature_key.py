# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from math import floor

# Package
import pygame

# Local
from real_time_visualiser.widgets.widget import Widget
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.utilities.colours import *
from real_time_visualiser.widgets.feature_key.feature_button import FeatureButton


class FeatureKey(Widget):
    def __init__(
            self,
            parent_width: int,
            parent_height: int,
            x_start_perc: float,
            y_start_perc: float,
            width_perc: float,
            height_perc: float,
            data: Data
    ):
        super().__init__(
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc, bg_colour=WID_BG
        )
        self.data = data
        self.font_s = pygame.font.SysFont("verdana", int(self._width / 30))
        self.font_m_bold = pygame.font.SysFont("verdana", int(self._width / 20), bold=True)
        self.font_l = pygame.font.SysFont("verdana", int(self._width / 10))

        current_width, current_height = self.get_size()
        button_w = 46
        self.buttons = {
            name:
            FeatureButton(
                parent_width=current_width,
                parent_height=current_height,
                x_start_perc=(2.5 + (i % 2) * button_w + (i % 2) * 2.25),
                y_start_perc=10 + 8 * floor(i / 2),
                width_perc=button_w,
                height_perc=7,
                name=name,
                callback=self.button_clicked,
                bg_colour=DARK_GRAY,
                indicator_colour=colour,
                is_active=data.check_if_active_feature(name)
            ) for i, (name, colour) in enumerate(data.get_all_feature_names_and_colours_for_selected_timescale().items())
        }

    def on_click(self, event: pygame.event.Event):
        for b in self.buttons.values():
            b.on_click(event)

    def button_clicked(self, name: str):
        self.data.toggle_feature(name)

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
            self.bg_colour,
            (self._x, self._y, self._width, self._height),
            border_radius=self.border_radius
        )

        x, y = self.get_position()
        top_margin = self._width / 30
        left_margin = self._width / 26

        # Title
        ohlc_surface = self.font_m_bold.render("Feature Key", True, WHITE)
        surface.blit(ohlc_surface, (x + left_margin, y + top_margin))

        for b in self.buttons.values():
            b.draw(surface, self.get_size(), self.get_position())
