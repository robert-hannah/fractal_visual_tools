# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from random import randint

# Package

# Local

class Candle:
    def __init__(self, timestamp_ms: int, o: float, h: float, l: float, c: float, v: float):
        self.timestamp_ms = timestamp_ms
        self.o = o
        self.h = h
        self.l = l
        self.c = c
        self.v = v



def test_candle(low: int = 60_000, high: int = 100_000) -> Candle:
    quart = int((high - low) / 4)
    return Candle(
        timestamp_ms=int(randint(0, 1000000000)),
        h=float(randint(high - quart, high)),
        l=float(randint(low, low + quart)),
        o=float(randint(low + quart, high - quart)),
        c=float(randint(low + quart, high - quart)),
        v=float(randint(low, high))
    )
