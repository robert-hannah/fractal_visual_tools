# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Agent Training Area: environment_1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local


class AccountData:
    def __init__(
            self,
            total_account_value: float,
            account_value_available: float,
            account_value_in_trades_excluding_margin: float,
            account_value_in_trades_including_margin: float,
            margin_call_percentage: float,  # 1.0 == 100 % == margin call triggered
            current_leverage: float
    ):
        self.total_account_value = total_account_value
        self.account_value_available = account_value_available
        self.account_value_in_trades_excluding_margin = account_value_in_trades_excluding_margin
        self.account_value_in_trades_including_margin = account_value_in_trades_including_margin
        self.margin_call_percentage = margin_call_percentage
        self.current_leverage = current_leverage
