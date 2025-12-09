# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
import time
from random import randint

# Package
import numpy as np

# Local
from real_time_visualiser import visualiser
from real_time_visualiser.internal_types.timescale import Timescale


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

def build_test_feature_registry() -> dict[str, dict[str, dict[str, list[float | int]]]]:
    feature_registry = {}

    for ts in Timescale:
        features = {
            "EMA_50": { "EMA": [i for i in range(100_000, 60_000, -1_250)] },
            "SMA_24": { "SMA": [np.sin(i) * 22_000 + 80_000 for i in np.linspace(0, (np.pi / 4) * 32, num=32, endpoint=False)] },
            "RSI_24": { "RSI": [np.sin(i) * 40 + 50 for i in np.linspace(0, (np.pi / 4) * 32, num=32, endpoint=False)] },
            "MACD_24_12_24" : {
                "MACD": [np.sin(i) * 100 for i in np.linspace(0, (np.pi / 4) * 32, num=32, endpoint=False)],
                "SIGNAL":  [np.cos(i) * 50 for i in np.linspace(0, (np.pi / 10) * 32, num=32, endpoint=False)],
                "HISTOGRAM": [np.cos(i) * 20 for i in np.linspace(0, (np.pi / 5) * 32, num=32, endpoint=False)]
            }
        }
        feature_registry[ts.name] = features

    return feature_registry

def build_account_data() -> dict[str, float | int]:
    return {
        "total_account_value": 12345.67,
        "account_value_available": 123.456,
        "account_value_in_trades_excluding_margin": 4526.1,
        "account_value_in_trades_including_margin": 523,
        "margin_call_percentage": 0.4,
        "current_leverage": 4.5
    }

def build_trade_overview() -> dict[str, float | int]:
    return {
        "value_in_active_trades": 453.6743,
        "active_trade_count": 5,
        "value_in_pending_trades": 32.1,
        "pending_trade_count": 2,
        "long_trades_active_or_pending_count": 6,
        "short_trades_active_or_pending_count": 1,
        "all_trades_active_or_pending_count": 7
    }

def build_trade_log() -> list[dict[str, float | int]]:
    return []

if __name__ == "__main__":
    visualiser.start_visual()

    while True:
        visualiser.update_data(
            build_test_price_registry(),
            build_test_feature_registry(),
            build_account_data(),
            build_trade_overview(),
            build_trade_log()
        )
        time.sleep(5)
