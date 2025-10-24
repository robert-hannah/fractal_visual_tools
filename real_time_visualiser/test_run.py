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
from real_time_visualiser import visualiser
from real_time_visualiser.internal_types.candle import test_candle, Candle


if __name__ == "__main__":
    visualiser.start_visual()

    pattern_candles = [
        Candle(100, 70_000, 100_000, 60_000, 90_000, 0)
        for _ in range(32)
    ]
    is_rand = True

    while True:
        if is_rand:
            test_candles = [test_candle() for _ in range(32)]
            visualiser.update_data(test_candles)
            time.sleep(5)
            is_rand = False

        else:
            visualiser.update_data(pattern_candles)
            time.sleep(2)
            is_rand = True

        # time.sleep(10000)
