# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import numpy as np
import pandas as pd

# Constants
STARTING_BALANCE = 10_000.0


def build_daily_equity_matrix(
    trades: pd.DataFrame,
    starting_balance: float = STARTING_BALANCE,
) -> pd.DataFrame:
    """
    Reconstruct each run's equity curve and resample to daily resolution.

    Returns a DataFrame indexed by date (UTC, daily) with one column per run_id.
    Forward-filled so quiet days inherit the prior balance; pre-trade days
    sit at the starting balance.

    Resolution choice: 100 runs × 153k trades = 15M points; daily gives
    ~730 points per run which renders smoothly while preserving shape.
    """
    if trades.empty:
        return pd.DataFrame()

    # cumulative balance after each closed trade, per run
    working = trades[["run_id", "close_time", "result_value"]].copy()
    working["balance"] = (
        working.groupby("run_id", observed=True)["result_value"].cumsum()
        + starting_balance
    )

    # End-of-day balance per run: last cumulative balance on that day
    working["date"] = working["close_time"].dt.floor("D")
    eod = (
        working.groupby(["date", "run_id"], observed=True)["balance"]
        .last()
        .unstack("run_id")
        .sort_index()
    )

    # Reindex onto a continuous daily axis spanning min→max close date
    full_index = pd.date_range(eod.index.min(), eod.index.max(), freq="D", tz="UTC")
    eod = eod.reindex(full_index)
    eod.index.name = "date"

    # Carry balance forward through quiet days; backfill pre-first-trade
    # with the starting balance (a run that hasn't traded yet sits at $10k)
    eod = eod.ffill().fillna(starting_balance)
    return eod


def percentile_bands(
    equity_matrix: pd.DataFrame,
    percentiles: tuple[float, ...] = (5, 25, 50, 75, 95),
) -> pd.DataFrame:
    """Compute percentile bands across runs at each timestamp."""
    if equity_matrix.empty:
        return pd.DataFrame()
    out = pd.DataFrame(
        np.nanpercentile(equity_matrix.values, percentiles, axis=1).T,
        index=equity_matrix.index,
        columns=[f"p{int(p)}" for p in percentiles],
    )
    return out


def drawdown_matrix(equity_matrix: pd.DataFrame) -> pd.DataFrame:
    """Drawdown as fraction-from-peak, per run. Always <= 0."""
    if equity_matrix.empty:
        return pd.DataFrame()
    running_peak = equity_matrix.cummax()
    return (equity_matrix - running_peak) / running_peak
