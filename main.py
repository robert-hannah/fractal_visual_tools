# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
import time

# Package

# Local
from package import controller
from package.pygame.internal_types.candle import test_candle, Candle


if __name__ == "__main__":
    controller.start_visual()

    pattern_candles = [
        Candle(100, 70_000, 100_000, 60_000, 90_000, 0)
        for _ in range(32)
    ]
    is_rand = True

    while True:
        if is_rand:
            test_candles = [test_candle() for _ in range(32)]
            controller.update_data(test_candles)
            time.sleep(2000)
            is_rand = False

        else:
            controller.update_data(pattern_candles)
            time.sleep(2)
            is_rand = True

        # time.sleep(10000)
