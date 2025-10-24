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
from real_time_visualiser.internal_types.timescale import Timescale
from real_time_visualiser.widgets.timescale_selector.timescale_button import TimescaleButton
from real_time_visualiser.utilities.colours import *



class TimescaleSelector(Widget):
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
        current_width, current_height = self.get_size()
        button_w = 14
        self.data = data
        self.buttons = [
            TimescaleButton(
                parent_width=current_width,
                parent_height=current_height,
                x_start_perc=(2.5 + i * button_w + i * 2.25),
                y_start_perc=10,
                width_perc=button_w,
                height_perc=80,
                timescale=ts,
                callback=self.button_clicked,
                bg_colour=PURPLE if ts == data.selected_timescale else DARK_GRAY
            ) for i, ts in enumerate(Timescale)
        ]

    def on_click(self, event: pygame.event.Event):
        for b in self.buttons:
            b.on_click(event)

    def button_clicked(self, timescale: Timescale):
        # Reference to the top-level data object
        self.data.selected_timescale = timescale

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = None
    ):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)
        pygame.draw.rect(
            surface,
            self.bg_colour,
            (self._x, self._y, self._width, self._height),
            border_radius=self.border_radius
        )

        for b in self.buttons:
            b.draw(surface, self.get_size(), self.get_position())

        # for ts in Timescale:
            # print(ts)