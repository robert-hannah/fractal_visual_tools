# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import pandas as pd

# Local
from backtest_result_visualiser.core.equity import STARTING_BALANCE


def buy_and_hold_curve(
    prices: pd.DataFrame,
    start: pd.Timestamp,
    end: pd.Timestamp,
    starting_balance: float = STARTING_BALANCE,
) -> pd.Series:
    """
    Reconstruct a daily $10k → buy & hold BTC curve over [start, end].

    Uses the closing price at the first minute of each UTC day. Result is
    a Series indexed by daily UTC timestamps, naming the column 'buy_hold'.
    """
    mask = (prices["datetime"] >= start) & (prices["datetime"] <= end)
    window = prices.loc[mask, ["datetime", "close"]].copy()
    if window.empty:
        return pd.Series(dtype="float64", name="buy_hold")

    window["date"] = window["datetime"].dt.floor("D")
    daily_close = window.groupby("date", observed=True)["close"].last()

    units = starting_balance / daily_close.iloc[0]
    curve = (daily_close * units).rename("buy_hold")
    curve.index.name = "date"
    return curve


def buy_and_hold_return_pct(prices: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp) -> float:
    """Total % return of buy-and-hold over [start, end]."""
    curve = buy_and_hold_curve(prices, start, end)
    if curve.empty:
        return 0.0
    return (curve.iloc[-1] / curve.iloc[0] - 1.0) * 100.0
