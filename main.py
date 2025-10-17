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
from package.pygame.internal_types.candle import test_candle


if __name__ == "__main__":
    controller.start_visual()

    while True:
        time.sleep(2)
        test_candles = [test_candle() for _ in range(32)]
        controller.update_data(test_candles)
        # time.sleep(10000)
