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


_BASE_TIMESTAMP_MS = 1_700_000_000_000  # Fixed base so trades can reference candle timestamps
_CANDLE_INTERVAL_MS = 60_000  # 1-minute spacing


def build_test_price_registry(low: int = 60_000, high: int = 100_000) -> dict[str, list[dict[str, float | int]]]:
    price_registry = {}
    quart = int((high - low) / 4)
    for ts in Timescale:
        test_candles = [
            {
                "timestamp_ms": _BASE_TIMESTAMP_MS - i * _CANDLE_INTERVAL_MS,
                "open": float(randint(low + quart, high - quart)),
                "high": float(randint(high - quart, high)),
                "low": float(randint(low, low + quart)),
                "close": float(randint(low + quart, high - quart)),
                "volume": float(randint(low, high))
            }
            for i in range(32)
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
        "total_account_value": 12345.67,            # Amount of money free and invested, without current P/L considerations
        "account_value_available": 8223.456,
        "capital_deployed": 4122.21,

        # Margin-specific fields
        "current_leverage": 4.5,
        "full_notional_exposure": 4122.21 * 4.5,
        "equity": 12302.46,                         # total_account_value - unrealised_pnl
        "margin_rate": 0.02,                        # Defined by broker, typically 2%
        "unrealised_pnl": -43.21,                   # floating P&L on open positions — affects equity in real time
        "used_margin": 4122.21 * 4.5 * 0.02,        # actual margin locked up by broker by open positions, leverage and margin rate (~£371)
        "margin_level": 12302.46 / (4122.21 * 4.5 * 0.02),   # (equity / used_margin) * 100 — THE key risk metric
                                                    # e.g. 1347% = very safe, 110% = danger zone
        "margin_call_level": 1.0                    #
    }

def build_trade_overview() -> dict[str, float | int]:
    return {
        "value_in_active_trades": 453.6743,
        "active_trade_count": 5,
        "value_in_pending_trades": 32.1,
        "pending_trade_count": 2,
        "long_trades_active_or_pending_count": 6,
        "short_trades_active_or_pending_count": 1,
        "all_trades_active_or_pending_count": 7,
        "total_runtime_realised_pnl": -43.21,  # sum of floating P&L across all open trades
        "best_trade_pnl": 120.50,  # useful for display
        "worst_trade_pnl": -87.30,  # useful for risk display
        "win_rate": 0.67,
        "closed_trade_count": 12
    }

def build_trade_log() -> list[dict[str, float | int | str]]:
    # Two OPEN trades and two CLOSED trades, all with prices inside the candle range
    return [
        {
            "uid": "BTCUSD_L_0",
            "is_valid": True,
            "trade_size_value": 102.3,
            "trade_size_with_leverage_value": 402.3,
            "time_of_candle_ms": _BASE_TIMESTAMP_MS - 28 * _CANDLE_INTERVAL_MS,
            "time_of_signal_ms": _BASE_TIMESTAMP_MS - 28 * _CANDLE_INTERVAL_MS,
            "time_of_validation_ms": _BASE_TIMESTAMP_MS - 28 * _CANDLE_INTERVAL_MS,
            "time_of_execution_ms": _BASE_TIMESTAMP_MS - 27 * _CANDLE_INTERVAL_MS,
            "time_of_close_ms": 0,
            "ticker": "BTCUSD",
            "trade_direction": "LONG",
            "target_entry_price": 78_000.0,
            "actual_entry_price": 78_000.0,
            "stop_loss_value": 75_500.0,
            "stop_loss_percentage": 0.032,
            "take_profit_value": 83_000.0,
            "take_profit_percentage": 0.064,
            "actual_exit_price": 0.0,
            "risk_reward_ratio": 2.0,
            "signal_agent_name": "Agent0",
            "trade_state": "OPEN",
            "trade_result_value": 0.0,
            "trade_result_percentage": 0.0,
        },
        {
            "uid": "BTCUSD_S_1",
            "is_valid": True,
            "trade_size_value": 80.0,
            "trade_size_with_leverage_value": 320.0,
            "time_of_candle_ms": _BASE_TIMESTAMP_MS - 25 * _CANDLE_INTERVAL_MS,
            "time_of_signal_ms": _BASE_TIMESTAMP_MS - 25 * _CANDLE_INTERVAL_MS,
            "time_of_validation_ms": _BASE_TIMESTAMP_MS - 25 * _CANDLE_INTERVAL_MS,
            "time_of_execution_ms": _BASE_TIMESTAMP_MS - 24 * _CANDLE_INTERVAL_MS,
            "time_of_close_ms": 0,
            "ticker": "BTCUSD",
            "trade_direction": "SHORT",
            "target_entry_price": 85_000.0,
            "actual_entry_price": 85_000.0,
            "stop_loss_value": 87_000.0,
            "stop_loss_percentage": 0.024,
            "take_profit_value": 80_000.0,
            "take_profit_percentage": 0.059,
            "actual_exit_price": 0.0,
            "risk_reward_ratio": 2.5,
            "signal_agent_name": "Agent1",
            "trade_state": "OPEN",
            "trade_result_value": 0.0,
            "trade_result_percentage": 0.0,
        },
        {
            "uid": "BTCUSD_L_2",
            "is_valid": True,
            "trade_size_value": 120.0,
            "trade_size_with_leverage_value": 480.0,
            "time_of_candle_ms": _BASE_TIMESTAMP_MS - 10 * _CANDLE_INTERVAL_MS,
            "time_of_signal_ms": _BASE_TIMESTAMP_MS - 10 * _CANDLE_INTERVAL_MS,
            "time_of_validation_ms": _BASE_TIMESTAMP_MS - 10 * _CANDLE_INTERVAL_MS,
            "time_of_execution_ms": _BASE_TIMESTAMP_MS - 9 * _CANDLE_INTERVAL_MS,
            "time_of_close_ms": _BASE_TIMESTAMP_MS - 2 * _CANDLE_INTERVAL_MS,
            "ticker": "BTCUSD",
            "trade_direction": "LONG",
            "target_entry_price": 72_000.0,
            "actual_entry_price": 72_000.0,
            "stop_loss_value": 70_000.0,
            "stop_loss_percentage": 0.028,
            "take_profit_value": 76_000.0,
            "take_profit_percentage": 0.056,
            "actual_exit_price": 75_600.0,
            "risk_reward_ratio": 2.0,
            "signal_agent_name": "Agent0",
            "trade_state": "CLOSED",
            "trade_result_value": 95.40,
            "trade_result_percentage": 2.79,
        },
        {
            "uid": "BTCUSD_S_3",
            "is_valid": True,
            "trade_size_value": 90.0,
            "trade_size_with_leverage_value": 360.0,
            "time_of_candle_ms": _BASE_TIMESTAMP_MS - 5 * _CANDLE_INTERVAL_MS,
            "time_of_signal_ms": _BASE_TIMESTAMP_MS - 5 * _CANDLE_INTERVAL_MS,
            "time_of_validation_ms": _BASE_TIMESTAMP_MS - 5 * _CANDLE_INTERVAL_MS,
            "time_of_execution_ms": _BASE_TIMESTAMP_MS - 5 * _CANDLE_INTERVAL_MS,
            "time_of_close_ms": _BASE_TIMESTAMP_MS - 2 * _CANDLE_INTERVAL_MS,
            "ticker": "BTCUSD",
            "trade_direction": "SHORT",
            "target_entry_price": 90_000.0,
            "actual_entry_price": 90_000.0,
            "stop_loss_value": 92_000.0,
            "stop_loss_percentage": 0.022,
            "take_profit_value": 86_000.0,
            "take_profit_percentage": 0.044,
            "actual_exit_price": 91_350.0,
            "risk_reward_ratio": 2.0,
            "signal_agent_name": "Agent1",
            "trade_state": "CLOSED",
            "trade_result_value": -38.70,
            "trade_result_percentage": -1.52,
        },
    ]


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



# In the visualiser, explain margin level, used margin and call at X
# These three values sit on the margin note row beneath the rings, rendered in a single line coloured by danger state. Here's what each one actually means in context:
# Margin Level — this is the headline safety ratio, expressed as a multiple (e.g. 32.97×). It answers "how many times over can my equity cover my used margin right now?" Higher is safer. The widget computes it as equity / used_margin. At 32.97× you're extremely safe; as it approaches 1.0× you're at the call threshold. The ring visualises this as danger_fraction = call_level / margin_level, so the ring fills toward 100% as the level drops toward the call — which is the right visual direction (empty = safe, full = danger).
# Used Margin — the actual cash the broker has ring-fenced from your account as collateral against your open positions. It's not a loss, it's locked. Computed as full_notional_exposure × margin_rate, so at 4.5× leverage on £4,122 of deployed capital with a 2% margin rate, the broker locks up £4,122 × 4.5 × 0.02 = £371. The rest of your equity is free. If you close all trades, used margin returns to zero.
# Call at £X — the equity level at which your broker will issue a margin call, computed as used_margin × call_level. With call_level = 1.0, this is simply used_margin itself — meaning the call fires the moment your floating equity drops to equal what the broker has locked up. At the current numbers that's around £371, against equity of £12,302 — so you'd need to lose roughly £11,931 of unrealised value before it triggered. This figure is the most actionable of the three: it's a concrete £ floor your equity must not hit.
# The three together tell one story: you have £12,302 of equity, the broker has locked £371 of it, and you'd need to lose £11,931 before they act — which is why showing them on one line in the same colour as the margin risk ring is the right design choice.