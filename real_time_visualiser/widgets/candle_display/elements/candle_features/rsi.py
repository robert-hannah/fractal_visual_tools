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


class RSI(IndependentFeatureBase):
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

        # Style
        self.font = pygame.font.SysFont("verdana", int(self._width / 90))
        self.line_thickness = 2
        self.band_colour = LIGHT_GRAY
        self.overbought_colour = BLUE
        self.oversold_colour = BLUE

        # RSI bounds
        self.min_val = 0
        self.max_val = 100
        self.overbought_level = 70
        self.oversold_level = 30

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int],
            data: Data = Data(),
            price_to_pixel_calc: PriceToPixelCalc = None
    ):
        # --- Base setup ---
        self.draw_independent_feature_base(surface, parent_size, parent_position, data, price_to_pixel_calc)
        self.update_with_parent(*parent_size, *parent_position)

        # --- Data fetch ---
        rsi_data = data.fetch_independent_feature_by_index(self.feature_index, "RSI")
        if not rsi_data or "RSI" not in rsi_data:
            return

        series = rsi_data["RSI"]
        if not series:
            return

        # --- Coordinate setup ---
        spacer = (self._width * 0.91) / (32 * 6.06)
        x_start = self._x + spacer * 3.25  # align with candles

        # --- Helper for vertical placement ---
        def val_to_y(v: float) -> float:
            # Clamp RSI value within [min_val, max_val]
            v = max(self.min_val, min(self.max_val, v))
            y_bottom = self._y + self._height
            return y_bottom - (v - self.min_val) / (self.max_val - self.min_val) * self._height

        def draw_transparent_rect(surface, colour, rect, alpha):
            """Draw a rectangle with alpha transparency onto a surface."""
            temp_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            r, g, b = colour
            temp_surface.fill((r, g, b, alpha))  # RGBA
            surface.blit(temp_surface, rect.topleft)

        # --- Draw RSI bounds ---
        y_overbought = val_to_y(self.overbought_level)
        y_oversold = val_to_y(self.oversold_level)

        # Overbought zone (70–100)
        rect_overbought = pygame.Rect(self._x, self._y * 1.003, self._width, y_overbought - self._y)
        draw_transparent_rect(surface, self.overbought_colour, rect_overbought, alpha=60)

        # Oversold zone (0–30)
        rect_oversold = pygame.Rect(self._x, y_oversold, self._width, (self._y * 1.001 + self._height) - y_oversold)
        draw_transparent_rect(surface, self.oversold_colour, rect_oversold, alpha=60)

        # --- Prepare RSI series ---
        series = list(reversed(series))  # maintain right-to-left temporal alignment

        points = [
            (x_start + j * spacer * 6, val_to_y(val))
            for j, val in enumerate(series)
        ]
        if len(points) < 2:
            return

        # --- Smooth curve ---
        xs = np.array([p[0] for p in points])
        ys = np.array([p[1] for p in points])
        try:
            interpolator = PchipInterpolator(xs, ys)
            smooth_xs = np.linspace(xs[0], xs[-1], num=len(xs) * 5)
            smooth_ys = interpolator(smooth_xs)
        except ValueError:
            # fallback if interpolation fails
            smooth_xs, smooth_ys = xs, ys

        smooth_points = list(zip(smooth_xs, smooth_ys))
        draw_thick_aaline_above(surface, self.band_colour, smooth_points, thickness=self.line_thickness)

        # region Text
        ob_label = self.font.render("OVERBOUGHT", True, ACCENT)
        os_label = self.font.render("OVERSOLD", True, ACCENT)
        title_label = self.font.render("RSI", True, ACCENT)
        surface.blit(
            ob_label,
            (self._x + self._width * 0.91, self._y + self._height * 0.1)
        )
        surface.blit(
            os_label,
            (self._x + self._width * 0.92,  self._y + self._height * 0.83)
        )
        surface.blit(
            title_label,
            (self._x + self._width * 0.01,  self._y + self._height * 0.05)
        )

        y_axis_1 = self.font.render("75", True, WHITE)
        y_axis_2 = self.font.render("50", True, WHITE)
        y_axis_3 = self.font.render("25", True, WHITE)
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
        if (self._x <= mouse_x <= self._x + self._width and
                self._y <= mouse_y <= self._y + self._height):
            # Draw vertical line
            pygame.draw.line(
                surface, ACCENT, (mouse_x, self._y), (mouse_x, self._y + self._height), 1
            )

            # Draw horizontal line
            pygame.draw.line(
                surface, ACCENT, (self._x, mouse_y), (self._x + self._width * 1.015, mouse_y), 1
            )

            # Draw value label
            current_val = self.max_val - (mouse_y - self._y) / self._height * (self.max_val - self.min_val)
            label_text = f"{current_val:5.2f}"
            label_surface = self.font.render(label_text, True, MED_BLUE)

            # Place a small filled background behind text (optional, for contrast)
            label_rect = label_surface.get_rect(midleft=(self._x + self._width * 1.015, mouse_y))
            pygame.draw.rect(surface, ACCENT, label_rect.inflate(self._width / 70, self._height / 20), border_radius=4)
            surface.blit(label_surface, label_rect),
        # endregion
