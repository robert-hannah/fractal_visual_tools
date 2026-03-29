# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Agent Training Area: environment_1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local


class Trade:
    def __init__(
            self,
            uid: str,
            is_valid: bool,
            trade_size_value: float,
            trade_size_with_leverage_value: float,
            time_of_candle_ms: int,
            time_of_signal_ms: int,
            time_of_validation_ms: int,
            time_of_execution_ms: int,
            time_of_close_ms: int,
            ticker: str,
            trade_direction: str,
            target_entry_price: float,
            actual_entry_price: float,
            stop_loss_value: float,
            stop_loss_percentage: float,
            take_profit_value: float,
            take_profit_percentage: float,
            actual_exit_price: float,
            risk_reward_ratio: float,
            signal_agent_name: str,
            trade_state: str,
            trade_result_value: float,
            trade_result_percentage: float,
    ):
        self.uid = uid
        self.is_valid = is_valid
        self.trade_size_value = trade_size_value
        self.trade_size_with_leverage_value = trade_size_with_leverage_value
        self.time_of_candle_ms = time_of_candle_ms
        self.time_of_signal_ms = time_of_signal_ms
        self.time_of_validation_ms = time_of_validation_ms
        self.time_of_execution_ms = time_of_execution_ms
        self.time_of_close_ms = time_of_close_ms
        self.ticker = ticker
        self.trade_direction = trade_direction
        self.target_entry_price = target_entry_price
        self.actual_entry_price = actual_entry_price
        self.stop_loss_value = stop_loss_value
        self.stop_loss_percentage = stop_loss_percentage
        self.take_profit_value = take_profit_value
        self.take_profit_percentage = take_profit_percentage
        self.actual_exit_price = actual_exit_price
        self.risk_reward_ratio = risk_reward_ratio
        self.signal_agent_name = signal_agent_name
        self.trade_state = trade_state
        self.trade_result_value = trade_result_value
        self.trade_result_percentage = trade_result_percentage
