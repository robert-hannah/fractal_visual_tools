# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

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


def build_mtm_equity_matrix(
    trades: pd.DataFrame,
    prices: pd.DataFrame,
    starting_balance: float = STARTING_BALANCE,
) -> pd.DataFrame:
    """
    Reconstruct each run's *mark-to-market* daily equity curve — i.e. with
    open positions marked against each end-of-day BTC close.

    Returns DataFrame indexed by daily UTC date, one column per run_id.

    This is the realistic risk view: a long held overnight through a flash
    crash will show the unrealised loss on the curve, not just the eventual
    realised P&L on close.
    """
    if trades.empty:
        return pd.DataFrame()

    # Daily close prices for marking, keyed by date
    daily_close = (
        prices.assign(date=prices["datetime"].dt.floor("D"))
        .groupby("date", observed=True)["close"]
        .last()
        .sort_index()
    )
    # Entry-price lookup by timestamp
    px_by_ts = prices.set_index("timestamp")["close"]

    rt = trades[[
        "run_id", "direction", "size_value", "result_value",
        "time_of_open_s", "time_of_close_s", "open_time", "close_time",
    ]].copy()

    # Entry price = price at the minute the trade opened
    rt["entry_price"] = rt["time_of_open_s"].map(px_by_ts)
    # Some opens may fall in a missing minute — ffill from the preceding minute
    rt["entry_price"] = rt["entry_price"].ffill()
    # Drop trades for which entry price is still missing
    rt = rt.dropna(subset=["entry_price"])

    rt["direction_sign"] = np.where(rt["direction"] == "Long", 1.0, -1.0)
    rt["open_date"] = rt["open_time"].dt.floor("D")
    rt["close_date"] = rt["close_time"].dt.floor("D")

    # Realised cumulative P&L per (run, date) — sums P&L on the day each trade closed
    realised = (
        rt.groupby(["close_date", "run_id"], observed=True)["result_value"]
        .sum()
        .unstack("run_id", fill_value=0.0)
        .sort_index()
        .cumsum()
    )

    # Build the daily axis spanning every day from earliest open to latest close
    eod_index = pd.date_range(
        rt["open_date"].min(), rt["close_date"].max(), freq="D", tz="UTC"
    )
    realised = realised.reindex(eod_index, method="ffill").fillna(0.0)

    # Unrealised P&L: for each EOD we sum (mark - entry) * size * sign for trades
    # currently open. Only multi-day trades (open_date != close_date) contribute
    # to *inter-day* MTM — same-day trades are reflected in `realised` on the day
    # they close. We explode each multi-day trade into one row per day it's open.
    multi = rt[rt["open_date"] != rt["close_date"]].copy()
    unrealised_matrix = pd.DataFrame(0.0, index=eod_index, columns=realised.columns)

    if not multi.empty:
        # Each trade is "open at EOD" on dates [open_date, close_date - 1 day]
        # Vectorised: build the row-per-eod frame
        days_held = (
            (multi["close_date"] - multi["open_date"]).dt.days.astype("int64").to_numpy()
        )
        idx_repeat = np.repeat(np.arange(len(multi)), days_held)
        if len(idx_repeat) > 0:
            day_offsets = np.concatenate([np.arange(d) for d in days_held])
            base = multi.iloc[idx_repeat].copy().reset_index(drop=True)
            # Use a DatetimeIndex so the timedelta addition is vectorised
            open_dates = pd.DatetimeIndex(base["open_date"])
            base["eod"] = open_dates + pd.to_timedelta(day_offsets, unit="D")
            base["mark_price"] = base["eod"].map(daily_close)
            # If an EOD has no price (gap), forward-fill from earlier prices.
            # Sort by eod first so ffill walks chronologically.
            base = base.sort_values("eod")
            base["mark_price"] = base["mark_price"].ffill()
            base["unrealised"] = (
                base["size_value"]
                * (base["mark_price"] - base["entry_price"]) / base["entry_price"]
                * base["direction_sign"]
            )

            unrealised_matrix = (
                base.groupby(["eod", "run_id"], observed=True)["unrealised"]
                .sum()
                .unstack("run_id", fill_value=0.0)
            )
            # Align to full eod range and ensure same column set
            unrealised_matrix = unrealised_matrix.reindex(eod_index, fill_value=0.0)
            unrealised_matrix = unrealised_matrix.reindex(columns=realised.columns, fill_value=0.0)

    equity = realised + unrealised_matrix + starting_balance
    equity.index.name = "date"
    return equity
