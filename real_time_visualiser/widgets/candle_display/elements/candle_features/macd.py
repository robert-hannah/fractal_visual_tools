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
            feature_index: int
    ):
        super().__init__(
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc, feature_index
        )

        # Appearance
        self.font = pygame.font.SysFont("verdana", int(self._width / 90))
        self.hist_positive_colour = GREEN
        self.hist_negative_colour = RED
        self.macd_line_colour = GOLD
        self.signal_line_colour = CYAN
        self.line_thickness = 2

        # Internal scale (auto-scaled from MACD values)
        self.max_abs_val = 1.0

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int],
            data: Data = Data(),
            price_to_pixel_calc: PriceToPixelCalc = None
    ):
        # Base setup
        self.draw_independent_feature_base(surface, parent_size, parent_position, data, price_to_pixel_calc)
        self.update_with_parent(*parent_size, *parent_position)

        macd_data: dict[str, list[float | int]] = \
            data.fetch_independent_feature_by_index(self.feature_index, "MACD")
        if (
                not macd_data
                or "MACD" not in macd_data.keys()
                or "SIGNAL" not in macd_data.keys()
                or "HISTOGRAM" not in macd_data.keys()
        ):
            print("oops, MACD data not found!")
            return

        # Reverse to draw left → right (This also copies to avoid mutating the original data)
        macd_values = macd_data["MACD"][::-1]
        signal_values = macd_data["SIGNAL"][::-1]
        hist_values = macd_data["HISTOGRAM"][::-1]

        # --- Scaling setup ---
        all_vals = macd_values + signal_values + hist_values
        if not all_vals:
            return
        self.max_abs_val = max(abs(min(all_vals)), abs(max(all_vals)), 1e-6)

        # --- Coordinate setup ---
        spacer = (self._width * 0.91) / (32 * 6.06)
        x_start = self._x + spacer * 3.25  # Aligns with candle columns
        y_center = self._y + self._height / 2
        y_scale = self._height / (2.4 * self.max_abs_val)  # Using 2.4 so we have some padding

        def val_to_y(v: float) -> float:
            return y_center - v * y_scale

        def y_to_val(y: float) -> float:
            return (y_center - y) / y_scale

        def draw_transparent_rect(surface, colour, rect, alpha):
            """Draw a rectangle with alpha transparency onto a surface."""
            temp_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            r, g, b = colour
            temp_surface.fill((r, g, b, alpha))  # RGBA
            surface.blit(temp_surface, rect.topleft)


        # --- Draw histogram ---
        bar_width = spacer * 4.8
        for j, val in enumerate(hist_values):
            colour = self.hist_positive_colour if val >= 0 else self.hist_negative_colour
            x = x_start + j * spacer * 6
            y_top = val_to_y(max(val, 0))
            y_bottom = val_to_y(min(val, 0))
            rect = pygame.Rect(x - bar_width / 2, min(y_top, y_bottom), bar_width, abs(y_bottom - y_top))
            draw_transparent_rect(surface, colour, rect, alpha=160)

        # --- Draw MACD & Signal lines ---
        def draw_smooth_line(values: list[float], colour: tuple[int, int, int]):
            if len(values) < 2:
                return

            xs = np.linspace(0, len(values) - 1, len(values))
            ys = np.array([val_to_y(v) for v in values])
            xs_world = x_start + xs * spacer * 6

            interpolator = PchipInterpolator(xs_world, ys)
            smooth_xs = np.linspace(xs_world[0], xs_world[-1], num=len(xs_world) * 5)
            smooth_ys = interpolator(smooth_xs)

            smooth_points = list(zip(smooth_xs, smooth_ys))
            draw_thick_aaline_above(surface, colour, smooth_points, thickness=self.line_thickness)

        draw_smooth_line(macd_values, self.macd_line_colour)
        draw_smooth_line(signal_values, self.signal_line_colour)

        # region Text
        ob_label = self.font.render("MACD", True, self.macd_line_colour)
        os_label = self.font.render("SIGNAL", True, self.signal_line_colour)
        surface.blit(
            ob_label,
            (self._x + self._width * 0.93, self._y + self._height * 0.1)
        )
        surface.blit(
            os_label,
            (self._x + self._width * 0.93,  self._y + self._height * 0.25)
        )

        y_axis_1 = self.font.render(f"{y_to_val(self._y + self._height * 0.25):.1f}", True, WHITE)
        y_axis_2 = self.font.render(f"{y_to_val(self._y + self._height * 0.5):.1f}", True, WHITE)
        y_axis_3 = self.font.render(f"{y_to_val(self._y + self._height * 0.75):.1f}", True, WHITE)
        surface.blit(
            y_axis_1,
            (self._x + self._width * 1.01, self._y + self._height * 0.2)
        )
        surface.blit(
            y_axis_2,
            (self._x + self._width * 1.01, self._y + self._height * 0.45)
        )
        surface.blit(
            y_axis_3,
            (self._x + self._width * 1.01, self._y + self._height * 0.7)
        )
        # endregion

        # region Cursor
        # Get mouse position
        mouse_x, mouse_y = pygame.mouse.get_pos()

        # Check if mouse is inside widget boundaries
        if self._x <= mouse_x <= self._x + self._width and self._y <= mouse_y <= self._y + self._height:
            # Draw vertical line
            pygame.draw.line(
                surface, ACCENT, (mouse_x, self._y), (mouse_x, self._y + self._height), 1
            )

            # Draw horizontal line
            pygame.draw.line(
                surface, ACCENT, (self._x, mouse_y), (self._x + self._width * 1.015, mouse_y), 1
            )

            # Draw value label
            current_val = y_to_val(mouse_y)
            label_text = f"{current_val:.1f}"
            label_surface = self.font.render(label_text, True, MED_BLUE)

            # Place a small filled background behind text (optional, for contrast)
            label_rect = label_surface.get_rect(midleft=(self._x + self._width * 1.015, mouse_y))
            pygame.draw.rect(surface, ACCENT, label_rect.inflate(self._width / 70, self._height / 20), border_radius=4)
            surface.blit(label_surface, label_rect),
        # endregion
