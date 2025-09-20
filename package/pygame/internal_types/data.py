# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FRACTAL LiveVisuals: Iteration 1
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
        self.trades: list[tuple[float, float, float, float]] = []
        self.features: dict[str, float] = {}

        if candles:
            self.populate_candles_from_fractal(candles)


    def populate_candles_from_fractal(self, candles):
        self.candles = candles
