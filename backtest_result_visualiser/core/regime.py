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
SHORT_SMA_DAYS = 50
LONG_SMA_DAYS = 200

REGIME_BULL = "Bull"
REGIME_BEAR = "Bear"
REGIME_CHOP = "Chop"
REGIME_UNKNOWN = "Unknown"     # Days before SMA-200 is defined

REGIME_ORDER = (REGIME_BULL, REGIME_CHOP, REGIME_BEAR, REGIME_UNKNOWN)


def daily_price_with_smas(prices: pd.DataFrame) -> pd.DataFrame:
    """
    Resample minute-level prices to daily close + compute 50- and 200-day SMAs.

    Returns DataFrame indexed by UTC date with columns: close, sma_50, sma_200.
    """
    daily = (
        prices.assign(date=prices["datetime"].dt.floor("D"))
        .groupby("date", observed=True)["close"]
        .last()
        .sort_index()
        .to_frame()
    )
    daily["sma_50"] = daily["close"].rolling(SHORT_SMA_DAYS, min_periods=SHORT_SMA_DAYS).mean()
    daily["sma_200"] = daily["close"].rolling(LONG_SMA_DAYS, min_periods=LONG_SMA_DAYS).mean()
    return daily


def classify_regimes(daily: pd.DataFrame) -> pd.Series:
    """
    Classify each day into Bull / Bear / Chop / Unknown.

    Rules (computed in-sample over the daily SMAs):
      Bull: close > SMA-200 AND SMA-50 > SMA-200
      Bear: close < SMA-200 AND SMA-50 < SMA-200
      Chop: anything else
      Unknown: SMA-200 not yet defined (first ~200 days)
    """
    close = daily["close"]
    sma_50 = daily["sma_50"]
    sma_200 = daily["sma_200"]

    bull = (close > sma_200) & (sma_50 > sma_200)
    bear = (close < sma_200) & (sma_50 < sma_200)
    undefined = sma_200.isna() | sma_50.isna()

    regime = pd.Series(REGIME_CHOP, index=daily.index, dtype="object")
    regime[bull.fillna(False)] = REGIME_BULL
    regime[bear.fillna(False)] = REGIME_BEAR
    regime[undefined] = REGIME_UNKNOWN
    regime.name = "regime"
    return regime


def regime_runs(regime: pd.Series) -> pd.DataFrame:
    """
    Compress the daily regime series into contiguous runs.

    Returns DataFrame with columns: regime, start, end, days.
    Useful for drawing coloured ribbons under the price chart.
    """
    if regime.empty:
        return pd.DataFrame(columns=["regime", "start", "end", "days"])

    changes = (regime != regime.shift()).cumsum()
    grouped = regime.groupby(changes)
    rows = []
    for _, segment in grouped:
        rows.append({
            "regime": segment.iloc[0],
            "start": segment.index[0],
            "end": segment.index[-1],
            "days": int(len(segment)),
        })
    return pd.DataFrame(rows)


def label_trades_with_regime(trades: pd.DataFrame, regime: pd.Series) -> pd.DataFrame:
    """
    Add a 'regime' column to a copy of `trades`, derived from the regime of
    the day the trade *opened* on. Open-day chosen (not close-day) because
    that's when the bet was placed.
    """
    out = trades.copy()
    open_date = out["open_time"].dt.floor("D")
    # Reindex regime onto the trade open dates, ffill for safety
    aligned = regime.reindex(regime.index.union(open_date.unique())).sort_index().ffill()
    out["regime"] = open_date.map(aligned)
    out["regime"] = out["regime"].fillna(REGIME_UNKNOWN)
    return out


def per_regime_summary(trades_with_regime: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate metrics per regime: trade count, win rate, avg P&L $, total P&L $,
    avg duration, long share, short share.

    Returned DataFrame is indexed by regime in REGIME_ORDER, with NaN-filled rows
    for regimes that had no trades (so the UI always renders the same shape).
    """
    rows = []
    for regime_name in REGIME_ORDER:
        sub = trades_with_regime[trades_with_regime["regime"] == regime_name]
        if sub.empty:
            rows.append({
                "regime": regime_name, "trade_count": 0, "win_rate": np.nan,
                "avg_result_value": np.nan, "total_result_value": 0.0,
                "avg_duration_minutes": np.nan, "long_share_pct": np.nan,
                "median_result_pct": np.nan,
            })
            continue
        rows.append({
            "regime": regime_name,
            "trade_count": int(len(sub)),
            "win_rate": float((sub["result_value"] > 0).mean() * 100.0),
            "avg_result_value": float(sub["result_value"].mean()),
            "total_result_value": float(sub["result_value"].sum()),
            "avg_duration_minutes": float(sub["duration_minutes"].mean()),
            "long_share_pct": float((sub["direction"] == "Long").mean() * 100.0),
            "median_result_pct": float(sub["result_pct"].median()),
        })
    return pd.DataFrame(rows).set_index("regime")


REGIME_COLOURS: dict[str, str] = {
    REGIME_BULL: "#3fb27f",
    REGIME_BEAR: "#e8556e",
    REGIME_CHOP: "#8a93a6",
    REGIME_UNKNOWN: "#3a4256",
}
