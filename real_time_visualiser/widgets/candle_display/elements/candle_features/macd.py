# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import numpy as np
from scipy.interpolate import PchipInterpolator

# Local
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.widgets.candle_display.price_to_pixel_calc import PriceToPixelCalc
from real_time_visualiser.widgets.candle_display.elements.candle_features.independent_feature_base import IndependentFeatureBase
from real_time_visualiser.utilities import *


class MACD(IndependentFeatureBase):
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
        self.draw_independent_feature_base(surface, parent_size, parent_position, data, price_to_pixel_calc)
        self.update_with_parent(*parent_size, *parent_position)



        # # Get feature dict
        # macds: dict[str, dict[str, list[float | int]]] = data.get_feature_for_selected_timescale(feature_type="EMA")
        # if not macds:
        #     return
        #
        # # Horizontal spacing (match candles)
        # spacer = self._width / (32 * 6.06)
        # x_start = self._x + spacer * 3.25  # centre align with candle bodies
        #
        # # Draw each EMA series
        # if emas:
        #     for i, (ema_name, ema_values) in enumerate(emas.items()):
        #         if not data.check_if_active_feature(ema_name):
        #             continue
        #         colour = IndicatorColourController.get_indicator_colour(ema_name)
        #         points = []
        #
        #         # Reverse if necessary (to draw left→right)
        #         ema_series = list(*ema_values.values())
        #         ema_series.reverse()  # Make sure we draw the latest candle last (far right)
        #         for j, val in enumerate(ema_series):
        #             # if price_to_pixel_calc.price_within_bounds(val):  # Not doing this for now as for some reason it didn't work and I don't wanna mess with the true form of the indicator
        #             pixel_y = price_to_pixel_calc.find_pixel_from_price(val)
        #             pixel_x = x_start + j * spacer * 6
        #             points.append((pixel_x, pixel_y))
        #
        #         # Draw connected EMA line
        #         if len(points) >= 2:
        #             xs, ys = zip(*points)
        #             xs, ys = np.array(xs), np.array(ys)
        #
        #             interpolator = PchipInterpolator(xs, ys)
        #             smooth_xs = np.linspace(xs[0], xs[-1], num=len(xs) * 5)  # 5x smoothness
        #             smooth_ys = interpolator(smooth_xs)
        #
        #             smooth_points = list(zip(smooth_xs, smooth_ys))
        #             draw_thick_aaline_above(surface, colour, smooth_points, thickness=2)
