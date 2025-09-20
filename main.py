# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local
from package import controller
from package.pygame.internal_types.candle import test_candle


if __name__ == "__main__":
    test_candles = [test_candle(high=100_000, low=60_000) for _ in range(32)]
    controller.start_visual(test_candles)
