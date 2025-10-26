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
from real_time_visualiser.internal_types.timescale import Timescale
from random import randint


def build_test_price_registry(low: int = 60_000, high: int = 100_000) -> dict[str, list[dict[str, float | int]]]:
    price_registry = {}
    quart = int((high - low) / 4)
    for ts in Timescale:
        test_candles = [
            {
                "timestamp_ms": int(randint(0, 1000000000)),
                "open": float(randint(low + quart, high - quart)),
                "high": float(randint(high - quart, high)),
                "low": float(randint(low, low + quart)),
                "close": float(randint(low + quart, high - quart)),
                "volume": float(randint(low, high))
            }
            for _ in range(32)
        ]
        price_registry[ts.name] = test_candles

    return price_registry


if __name__ == "__main__":
    visualiser.start_visual()

    while True:
        visualiser.update_data(build_test_price_registry())
        time.sleep(5)
