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
from real_time_visualiser.widgets.candle_display.price_to_pixel_calc import PriceToPixelCalc
from real_time_visualiser.utilities.colours import *
from real_time_visualiser.widgets.candle_display.elements import *
from real_time_visualiser.widgets.candle_display.elements.candle_features import *


class CandleDisplay(Widget):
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

        independent_features = self.create_independent_feature_widgets(data)
        match len(independent_features):
            case 0:
                self.standard_wid_size = (3, 4, 90, 90)
            case 1:
                self.standard_wid_size = (3, 4, 90, 73)
            case _:  # 2 or more - capped to 2
                self.standard_wid_size = (3, 4, 90, 57)

        current_width, current_height = self.get_size()

        self.children: list[Widget] = [
            XAxisLabels(
                current_width, current_height, *(3, 4, 90, 90)
            ),
            Grid(
                current_width, current_height, *self.standard_wid_size
            ),
            Candles(
                current_width, current_height, self.standard_wid_size[0], self.standard_wid_size[1],
                self.standard_wid_size[2] - 8, self.standard_wid_size[3]
            ),
            TradeOverlay(
                current_width, current_height, self.standard_wid_size[0], self.standard_wid_size[1],
                self.standard_wid_size[2] - 8, self.standard_wid_size[3]
            ),
            EMA(
                current_width, current_height, self.standard_wid_size[0], self.standard_wid_size[1],
                self.standard_wid_size[2] - 8, self.standard_wid_size[3]
            ),
            SMA(
                current_width, current_height, self.standard_wid_size[0], self.standard_wid_size[1],
                self.standard_wid_size[2] - 8, self.standard_wid_size[3]
            ),
            Cursor(
                current_width, current_height, self.standard_wid_size[0], self.standard_wid_size[1],
                self.standard_wid_size[2] + 1, self.standard_wid_size[3]
            ),
            PriceLine(
                current_width, current_height, self.standard_wid_size[0], self.standard_wid_size[1],
                self.standard_wid_size[2] + 1, self.standard_wid_size[3]
            ),
            TextOverlay(
                current_width, current_height, self.standard_wid_size[0], self.standard_wid_size[1] - 2,
                self.standard_wid_size[2] - 8, self.standard_wid_size[3]
            ),
            *independent_features
        ]

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = None,
            candle_zoom_factor = 1
    ):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)
        pygame.draw.rect(
            surface,
            self.bg_colour,
            (self._x, self._y, self._width, self._height),
            border_radius=self.border_radius
        )

        if data.is_not_none() and data.candles and data.features:
            # Build price conversion calc
            calc = PriceToPixelCalc(
                pixel_min=self._y + self._height * self.standard_wid_size[1] / 100,
                pixel_max=self._y + self._height * (self.standard_wid_size[1] + self.standard_wid_size[3]) / 100,
                price_min=data.find_price_value_range()[0],
                price_max=data.find_price_value_range()[1],
                zoom_factor=candle_zoom_factor
            )

            # Draw children
            for child in self.children:
                child.draw(
                    surface, parent_size=self.get_size(), parent_position=self.get_position(), data=data,
                    price_to_pixel_calc=calc
                )


    def create_independent_feature_widgets(self, data: Data) -> list[Widget]:
        active_independent_features = data.get_active_independent_features()
        features = []
        for i, feature_name in enumerate(active_independent_features):
            if "MACD" in feature_name:
                features.append(
                    MACD(
                        self._width, self._height, *(3, 78 + (i * -16), 90, 15),
                        feature_index=i
                    )
                )
            elif "RSI" in feature_name:
                features.append(
                    RSI(
                        self._width, self._height, *(3, 78 + (i * -16), 90, 15),
                        feature_index=i
                    )
                )

        return features
