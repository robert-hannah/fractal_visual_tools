# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import pygame
import numpy as np
from scipy.interpolate import PchipInterpolator

# Local
from real_time_visualiser.widgets.widget import Widget
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.widgets.candle_display.price_to_pixel_calc import PriceToPixelCalc
from real_time_visualiser.utilities import *


class SMA(Widget):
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
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc
        )

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int],
            data: Data = Data(),
            price_to_pixel_calc: PriceToPixelCalc = None
    ):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)

        # Get feature dict
        smas: dict[str, dict[str, list[float | int]]] = data.get_feature_for_selected_timescale(feature_type="SMA")
        if not smas:
            return

        # Horizontal spacing (match candles)
        spacer = self._width / (32 * 6.06)
        x_start = self._x + spacer * 3.25  # centre align with candle bodies

        # Draw each SMA series
        if smas:
            for i, (sma_name, sma_values) in enumerate(smas.items()):
                if not data.check_if_active_feature(sma_name):
                    continue
                color = IndicatorColourController.get_indicator_colour(sma_name)
                points = []

                # Reverse if necessary (to draw left→right)
                sma_series = list(*sma_values.values())
                sma_series.reverse()  # Make sure we draw the latest candle last (far right)
                for j, val in enumerate(sma_series):
                    # if price_to_pixel_calc.price_within_bounds(val):  # Not doing this for now as for some reason it didn't work and I don't wanna mess with the true form of the indicator
                    pixel_y = price_to_pixel_calc.find_pixel_from_price(val)
                    pixel_x = x_start + j * spacer * 6
                    points.append((pixel_x, pixel_y))

                # Draw connected SMA line
                if len(points) >= 2:
                    xs, ys = zip(*points)
                    xs, ys = np.array(xs), np.array(ys)

                    interpolator = PchipInterpolator(xs, ys)
                    smooth_xs = np.linspace(xs[0], xs[-1], num=len(xs) * 5)  # 5x smoothness
                    smooth_ys = interpolator(smooth_xs)

                    smooth_points = list(zip(smooth_xs, smooth_ys))
                    draw_thick_aaline_above(surface, color, smooth_points, thickness=2)
