# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Agent Training Area: environment_1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local


class TradeOverview:
    def __init__(
            self,
            value_in_active_trades: float,
            active_trade_count: int,
            value_in_pending_trades: float,
            pending_trade_count: int,
            long_trades_active_or_pending_count: int,
            short_trades_active_or_pending_count: int,
            all_trades_active_or_pending_count: int
    ):
        self.value_in_active_trades = value_in_active_trades
        self.active_trade_count = active_trade_count
        self.value_in_pending_trades = value_in_pending_trades
        self.pending_trade_count = pending_trade_count
        self.long_trades_active_or_pending_count = long_trades_active_or_pending_count
        self.short_trades_active_or_pending_count = short_trades_active_or_pending_count
        self.all_trades_active_or_pending_count = all_trades_active_or_pending_count
