# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local
from real_time_visualiser.internal_types.candle import Candle
from real_time_visualiser.internal_types.timescale import Timescale


class Data:
    def __init__(self):
        self.candles: dict[Timescale, list[Candle]] = {}
        # self.feature_key: dict[Timescale, list[int]] = {}
        self.selected_timescale: Timescale = Timescale.M1
        self._is_none = True

    def is_not_none(self):
        # This is weird here but makes sense in the bigger picture
        return not self._is_none

    def populate_from_fractal(self, candles: dict[str, list[dict[str, float | int]]]):
        self._is_none = False
        self.candles[Timescale.M1] = self._build_candles_from_raw_data(candles[Timescale.M1.name])
        self.candles[Timescale.M5] = self._build_candles_from_raw_data(candles[Timescale.M5.name])
        self.candles[Timescale.M15] = self._build_candles_from_raw_data(candles[Timescale.M15.name])
        self.candles[Timescale.M30] = self._build_candles_from_raw_data(candles[Timescale.M30.name])
        self.candles[Timescale.H1] = self._build_candles_from_raw_data(candles[Timescale.H1.name])
        self.candles[Timescale.H4] = self._build_candles_from_raw_data(candles[Timescale.H4.name])

    def get_candles_for_selected_timescale(self) -> list[Candle]:
        return self.candles[self.selected_timescale]

    # def get_features_for_selected_timescale(self):
        # return self.feature_key[self.selected_timescale]

    def find_price_value_range(self) -> tuple[float, float]:
        return (
            min([candle.l for candle in self.candles[self.selected_timescale]]),
            max([candle.h for candle in self.candles[self.selected_timescale]]),
        )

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
