# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from typing import Any

# Package

# Local
from real_time_visualiser.internal_types.candle import Candle
from real_time_visualiser.internal_types.timescale import Timescale
from real_time_visualiser.utilities import IndicatorColourController


class Data:
    def __init__(self):
        self.candles: dict[Timescale, list[Candle]] = {}
        self.features: dict[Timescale, dict[str, dict[str, list[float | int]]]] = {}
        self._active_features: list[str] = []
        self.selected_timescale: Timescale = Timescale.M1
        self._is_none = True

    def is_not_none(self):
        # This is weird here but makes sense in the bigger picture
        return not self._is_none

    def set_selected_timescale(self, timescale: Timescale):
        self.selected_timescale = timescale
        self._active_features = []

    def populate_from_fractal(self, data_dict: dict[str, Any]):
        candle_data = data_dict["candles"]
        self._is_none = False
        self.candles[Timescale.M1] = self._build_candles_from_raw_data(candle_data[Timescale.M1.name])
        self.candles[Timescale.M5] = self._build_candles_from_raw_data(candle_data[Timescale.M5.name])
        self.candles[Timescale.M15] = self._build_candles_from_raw_data(candle_data[Timescale.M15.name])
        self.candles[Timescale.M30] = self._build_candles_from_raw_data(candle_data[Timescale.M30.name])
        self.candles[Timescale.H1] = self._build_candles_from_raw_data(candle_data[Timescale.H1.name])
        self.candles[Timescale.H4] = self._build_candles_from_raw_data(candle_data[Timescale.H4.name])

        feature_data = data_dict["features"]
        self.features[Timescale.M1] = feature_data[Timescale.M1.name]
        self.features[Timescale.M5] = feature_data[Timescale.M5.name]
        self.features[Timescale.M15] = feature_data[Timescale.M15.name]
        self.features[Timescale.M30] = feature_data[Timescale.M30.name]
        self.features[Timescale.H1] = feature_data[Timescale.H1.name]
        self.features[Timescale.H4] = feature_data[Timescale.H4.name]

    def get_candles_for_selected_timescale(self) -> list[Candle]:
        return self.candles[self.selected_timescale]

    def get_all_feature_names_and_colours_for_selected_timescale(self) -> dict[str, tuple[int, int, int]]:
        if self.features:
            names = list(self.features[self.selected_timescale].keys())
            names.sort()
            return IndicatorColourController.get_indicator_colour_dict(names)
        else:
            return {}

    def get_feature_for_selected_timescale(self, feature_type: str) -> dict[str, dict[str, list[float | int]]]:
        return {
            k: v for k, v in self.features[self.selected_timescale].items()
            if feature_type.lower() in k.lower()
        }

    def find_price_value_range(self) -> tuple[float, float]:
        return (
            min([candle.l for candle in self.candles[self.selected_timescale]]),
            max([candle.h for candle in self.candles[self.selected_timescale]]),
        )

    def check_if_active_feature(self, feature_name: str) -> bool:
        return feature_name in self._active_features

    def toggle_feature(self, feature_name: str):
        if feature_name in self._active_features:
            self._active_features.remove(feature_name)
        else:
            self._active_features.append(feature_name)

    def get_active_independent_features(self):
        """
        Gets all active independent features, sorts and truncates list to 2 elements.
        """
        features = [
            feature_name for feature_name in self._active_features
            if "MACD" in feature_name or "RSI" in feature_name
        ]
        features.sort()
        return features[:2]

    def fetch_independent_feature_by_index(self, index: int, feature_type: str) -> dict[str, list[float | int]]:
        key = self.get_active_independent_features()[index]
        specific_features = self.get_feature_for_selected_timescale(feature_type=feature_type)
        return specific_features[key]

    @staticmethod
    def _build_candles_from_raw_data(data: list[dict[str, float | int]]) -> list[Candle]:
        candles = []
        for d in data:
            candles.append(Candle(
                d["timestamp_ms"],
                d["open"],
                d["high"],
                d["low"],
                d["close"],
                d["volume"]
            ))

        return candles
