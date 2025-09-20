# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local
from package.pygame.internal_types.candle import Candle
from package.pygame.internal_types.timescale import Timescale


class Data:
    def __init__(self, candles=None):
        self.candles: dict[Timescale, list[Candle]] = {}
        self.features: dict[Timescale, list[int]] = {}
        # self.trades: dict[Timescale, list[Candle]] = {}
        self.selected_timescale: Timescale = Timescale.M1

        if candles:
            self.populate_candles_from_fractal(candles)


    def populate_candles_from_fractal(self, candles):
        self.candles[self.selected_timescale] = candles
        self.features[self.selected_timescale] = []

    def get_data_for_selected_timescale(self):
        return self.candles[self.selected_timescale], self.features[self.selected_timescale]

    def find_price_value_range(self):
        return (
            min([candle.l for candle in self.candles[self.selected_timescale]]),
            max([candle.h for candle in self.candles[self.selected_timescale]]),
        )