# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Agent Training Area: environment_1
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local
from real_time_visualiser.internal_types.trade import Trade


class TradeLog:
    def __init__(
            self,
            trades: list[Trade]
    ):
        self.trades = trades
