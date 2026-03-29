# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from typing import Any, Optional

# Package

# Local
from real_time_visualiser.internal_types.candle import Candle
from real_time_visualiser.internal_types.timescale import Timescale
from real_time_visualiser.internal_types.account_data import AccountData
from real_time_visualiser.internal_types.trade_overview import TradeOverview
from real_time_visualiser.internal_types.trade_log import TradeLog
from real_time_visualiser.internal_types.trade import Trade
from real_time_visualiser.utilities import IndicatorColourController


class Data:
    def __init__(self):
        self.candles: dict[Timescale, list[Candle]] = {}
        self.features: dict[Timescale, dict[str, dict[str, list[float | int]]]] = {}
        self.account_data: Optional[AccountData] = None
        self.trade_overview: Optional[TradeOverview] = None
        self.trade_log: Optional[TradeLog] = None
        self._active_features: list[str] = []
        self.selected_timescale: Timescale = Timescale.M1
        self._is_none = True

    def is_not_none(self):
        # This is weird here but makes sense in the bigger picture
        return not self._is_none

    def set_selected_timescale(self, timescale: Timescale):
        self.selected_timescale = timescale
        self._active_features = []

    def populate_from_fractal(self, data_dict: dict[str, Any]):
        self._is_none = False

        candle_data = data_dict["candles"]
        if candle_data:
            self.candles[Timescale.M1] = self._build_candles_from_raw_data(candle_data[Timescale.M1.name])
            self.candles[Timescale.M5] = self._build_candles_from_raw_data(candle_data[Timescale.M5.name])
            self.candles[Timescale.M15] = self._build_candles_from_raw_data(candle_data[Timescale.M15.name])
            self.candles[Timescale.M30] = self._build_candles_from_raw_data(candle_data[Timescale.M30.name])
            self.candles[Timescale.H1] = self._build_candles_from_raw_data(candle_data[Timescale.H1.name])
            self.candles[Timescale.H4] = self._build_candles_from_raw_data(candle_data[Timescale.H4.name])

        feature_data = data_dict["features"]
        if feature_data:
            self.features[Timescale.M1] = feature_data[Timescale.M1.name]
            self.features[Timescale.M5] = feature_data[Timescale.M5.name]
            self.features[Timescale.M15] = feature_data[Timescale.M15.name]
            self.features[Timescale.M30] = feature_data[Timescale.M30.name]
            self.features[Timescale.H1] = feature_data[Timescale.H1.name]
            self.features[Timescale.H4] = feature_data[Timescale.H4.name]

        account_data = data_dict["account_data"]
        if account_data:
            self.account_data = AccountData(
                total_account_value=account_data["total_account_value"],
                account_value_available=account_data["account_value_available"],
                capital_deployed=account_data["capital_deployed"],
                current_leverage=account_data["current_leverage"],
                full_notional_exposure=account_data["full_notional_exposure"],
                equity=account_data["equity"],
                margin_rate=account_data["margin_rate"],
                unrealised_pnl=account_data["unrealised_pnl"],
                used_margin=account_data["used_margin"],
                margin_level=account_data["margin_level"],
                margin_call_level=account_data["margin_call_level"]
            )

        trade_overview = data_dict["trade_overview"]
        if trade_overview:
            self.trade_overview = TradeOverview(
                value_in_active_trades=trade_overview["value_in_active_trades"],
                active_trade_count=trade_overview["active_trade_count"],
                value_in_pending_trades=trade_overview["value_in_pending_trades"],
                pending_trade_count=trade_overview["pending_trade_count"],
                long_trades_active_or_pending_count=trade_overview["long_trades_active_or_pending_count"],
                short_trades_active_or_pending_count=trade_overview["short_trades_active_or_pending_count"],
                all_trades_active_or_pending_count=trade_overview["all_trades_active_or_pending_count"],
                total_runtime_realised_pnl=trade_overview["total_runtime_realised_pnl"],
                best_trade_pnl=trade_overview["best_trade_pnl"],
                worst_trade_pnl=trade_overview["worst_trade_pnl"],
                win_rate=trade_overview["win_rate"],
                closed_trade_count=trade_overview["closed_trade_count"]
            )

        trade_log = data_dict["trade_log"]
        if trade_log:
            self.trade_log = TradeLog(
                [
                    Trade(
                        uid=trade["uid"],
                        is_valid=trade["is_valid"],
                        trade_size_value=trade["trade_size_value"],
                        trade_size_with_leverage_value=trade["trade_size_with_leverage_value"],
                        time_of_candle_ms=trade["time_of_candle_ms"],
                        time_of_signal_ms=trade["time_of_signal_ms"],
                        time_of_validation_ms=trade["time_of_validation_ms"],
                        time_of_execution_ms=trade["time_of_execution_ms"],
                        time_of_close_ms=trade["time_of_close_ms"],
                        ticker=trade["ticker"],
                        trade_direction=trade["trade_direction"],
                        target_entry_price=trade["target_entry_price"],
                        actual_entry_price=trade["actual_entry_price"],
                        stop_loss_value=trade["stop_loss_value"],
                        stop_loss_percentage=trade["stop_loss_percentage"],
                        take_profit_value=trade["take_profit_value"],
                        take_profit_percentage=trade["take_profit_percentage"],
                        actual_exit_price=trade["actual_exit_price"],
                        risk_reward_ratio=trade["risk_reward_ratio"],
                        signal_agent_name=trade["signal_agent_name"],
                        trade_state=trade["trade_state"],
                        trade_result_value=trade["trade_result_value"],
                        trade_result_percentage=trade["trade_result_percentage"]
                    )
                    for trade in trade_log
                ]
            )

    def get_candles_for_selected_timescale(self) -> list[Candle]:
        return self.candles[self.selected_timescale]

    def get_all_feature_names_and_colours_for_selected_timescale(self) -> dict[str, tuple[int, int, int]]:
        if self.features:
            names = list(self.features[self.selected_timescale].keys())
            names.sort()
            return IndicatorColourController.get_indicator_colour_dict(names)
        else:
            return {}

    def get_feature_for_selected_timescale(self, feature_type: str) -> dict[str, dict[str, list[float | int]]]:
        return {
            k: v for k, v in self.features[self.selected_timescale].items()
            if feature_type.lower() in k.lower()
        }

    def find_price_value_range(self) -> tuple[float, float]:
        return (
            min([candle.l for candle in self.candles[self.selected_timescale]]),
            max([candle.h for candle in self.candles[self.selected_timescale]]),
        )

    def check_if_active_feature(self, feature_name: str) -> bool:
        return feature_name in self._active_features

    def toggle_feature(self, feature_name: str):
        if feature_name in self._active_features:
            self._active_features.remove(feature_name)
        else:
            self._active_features.append(feature_name)

    def get_active_independent_features(self):
        """
        Gets all active independent features, sorts and truncates list to 2 elements.
        """
        features = [
            feature_name for feature_name in self._active_features
            if "MACD" in feature_name or "RSI" in feature_name
        ]
        features.sort()
        return features[:2]

    def fetch_independent_feature_by_index(self, index: int, feature_type: str) -> dict[str, list[float | int]]:
        key = self.get_active_independent_features()[index]
        specific_features = self.get_feature_for_selected_timescale(feature_type=feature_type)
        return specific_features[key]

    @staticmethod
    def _build_candles_from_raw_data(data: list[dict[str, float | int]]) -> list[Candle]:
        candles = []
        for d in data:
            candles.append(Candle(
                d["timestamp_ms"],
                d["open"],
                d["high"],
                d["low"],
                d["close"],
                d["volume"]
            ))

        return candles
