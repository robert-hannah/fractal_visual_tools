# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Agent Training Area: environment_1
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local


class AccountData:
    def __init__(
            self,
            total_account_value: float,
            account_value_available: float,
            capital_deployed: float,

            current_leverage: float,
            full_notional_exposure: float,
            equity: float,
            margin_rate: float,
            unrealised_pnl: float,
            used_margin: float,
            margin_level: float,
            margin_call_level: float
    ):
        self.total_account_value = total_account_value
        self.account_value_available = account_value_available
        self.capital_deployed = capital_deployed

        self.current_leverage = current_leverage
        self.full_notional_exposure = full_notional_exposure
        self.equity = equity
        self.margin_rate = margin_rate
        self.unrealised_pnl = unrealised_pnl
        self.used_margin = used_margin
        self.margin_level = margin_level
        self.margin_call_level = margin_call_level
