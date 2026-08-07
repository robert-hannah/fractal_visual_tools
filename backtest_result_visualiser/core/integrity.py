# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard
from dataclasses import dataclass

# Package
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class HealthCheck:
    name: str
    status: str          # "ok" | "warn" | "bad"
    detail: str
    explanation: str     # plain-English of what's being checked


# Hard-cap: a trade with |result_pct| > 50 over a 1-min candle is almost
# certainly bad data, not a real outcome.
OUTLIER_PCT_THRESHOLD = 50.0


def run_health_checks(trades: pd.DataFrame, prices: pd.DataFrame) -> list[HealthCheck]:
    checks: list[HealthCheck] = []

    # --- 1. Duplicate (run_id, uid) combinations -------------------------
    dup_count = trades.duplicated(subset=["run_id", "uid"]).sum()
    if dup_count == 0:
        checks.append(HealthCheck(
            "Unique trade IDs", "ok",
            f"All {len(trades):,} (run_id, uid) pairs unique",
            "A duplicated UID inside a run would double-count P&L. Across runs, "
            "the same UID is fine — it's the same logical trade re-simulated.",
        ))
    else:
        checks.append(HealthCheck(
            "Unique trade IDs", "bad",
            f"{dup_count:,} duplicated (run_id, uid) pairs",
            "Same trade appears more than once in a single run — P&L is being "
            "double-counted. Investigate the data export.",
        ))

    # --- 2. Negative or zero duration -----------------------------------
    bad_dur = (trades["duration_minutes"] <= 0).sum()
    if bad_dur == 0:
        checks.append(HealthCheck(
            "Trade durations > 0", "ok",
            "No zero- or negative-duration trades",
            "A trade with duration ≤ 0 minutes has its close before its open. "
            "Indicates corrupted timestamps and breaks open-time reconstruction.",
        ))
    else:
        checks.append(HealthCheck(
            "Trade durations > 0", "bad",
            f"{bad_dur:,} trades with duration ≤ 0",
            "Open time was reconstructed from `close − duration`, so non-positive "
            "durations corrupt every timeline-based view. Filter or fix at source.",
        ))

    # --- 3. Trades inside the price-data window -------------------------
    price_min = int(prices["timestamp"].min())
    price_max = int(prices["timestamp"].max())
    out_of_window = (
        (trades["time_of_open_s"] < price_min) | (trades["time_of_close_s"] > price_max)
    ).sum()
    if out_of_window == 0:
        checks.append(HealthCheck(
            "Trades inside price window", "ok",
            f"All trades fit in {pd.to_datetime(price_min, unit='s')} → "
            f"{pd.to_datetime(price_max, unit='s')}",
            "Trades outside the price data range can't be marked-to-market and "
            "won't appear correctly on the timeline. Indicates a mismatch between "
            "the simulation data and the trade data.",
        ))
    else:
        checks.append(HealthCheck(
            "Trades inside price window", "warn",
            f"{out_of_window:,} trades extend outside the price-data window",
            "Some trades open or close outside the available price data. "
            "Open-position MTM drawdown will be approximated for these.",
        ))

    # --- 4. result_pct outliers ----------------------------------------
    extreme = (trades["result_pct"].abs() > OUTLIER_PCT_THRESHOLD).sum()
    if extreme == 0:
        checks.append(HealthCheck(
            "Trade-return outliers", "ok",
            f"All |result_pct| ≤ {OUTLIER_PCT_THRESHOLD:.0f}%",
            f"A single trade with > {OUTLIER_PCT_THRESHOLD:.0f}% return is almost "
            "always a data error (mis-scaled, wrong direction, or wrong size). "
            "If genuine, sanity-check the size and entry price.",
        ))
    else:
        worst = trades["result_pct"].abs().max()
        checks.append(HealthCheck(
            "Trade-return outliers", "warn",
            f"{extreme:,} trades with |return| > {OUTLIER_PCT_THRESHOLD:.0f}% "
            f"(worst {worst:.1f}%)",
            "Extreme single-trade returns dominate aggregate metrics. Inspect "
            "these before trusting Sharpe / expectancy.",
        ))

    # --- 5. Gaps in 1-minute price data --------------------------------
    expected_minutes = (price_max - price_min) // 60 + 1
    actual_minutes = len(prices)
    missing = expected_minutes - actual_minutes
    if missing <= 0:
        checks.append(HealthCheck(
            "Price-data completeness", "ok",
            f"{actual_minutes:,} candles, no gaps",
            "1-minute price data has no missing minutes across the backtest "
            "window. Open-position drawdown can be computed exactly.",
        ))
    elif missing < expected_minutes * 0.01:
        checks.append(HealthCheck(
            "Price-data completeness", "warn",
            f"{missing:,} missing 1-min candles ({missing/expected_minutes*100:.2f}%)",
            "Small gaps in price data. Mark-to-market values during gaps are "
            "forward-filled — acceptable for visual purposes.",
        ))
    else:
        checks.append(HealthCheck(
            "Price-data completeness", "bad",
            f"{missing:,} missing 1-min candles ({missing/expected_minutes*100:.2f}%)",
            "Significant price-data gaps. Any drawdown / regime / MTM metric "
            "is unreliable during the missing periods.",
        ))

    # --- 6. Trade count consistency across runs ------------------------
    counts_per_run = trades.groupby("run_id", observed=True).size()
    if len(counts_per_run) > 1:
        spread = (counts_per_run.max() - counts_per_run.min()) / counts_per_run.median()
        if spread < 0.05:
            checks.append(HealthCheck(
                "Cross-run trade-count consistency", "ok",
                f"Range {counts_per_run.min():,} – {counts_per_run.max():,} "
                f"(spread {spread*100:.1f}%)",
                "Trade counts are similar across Monte Carlo runs, as expected. "
                "Wide spread would suggest the runs are using different price "
                "data or different parameters.",
            ))
        elif spread < 0.20:
            checks.append(HealthCheck(
                "Cross-run trade-count consistency", "warn",
                f"Spread {spread*100:.1f}% between min ({counts_per_run.min():,}) "
                f"and max ({counts_per_run.max():,})",
                "Trade counts vary noticeably across runs. Acceptable if the "
                "strategy itself has stochastic trade-entry decisions.",
            ))
        else:
            checks.append(HealthCheck(
                "Cross-run trade-count consistency", "bad",
                f"Spread {spread*100:.1f}% (min {counts_per_run.min():,}, "
                f"max {counts_per_run.max():,})",
                "Trade counts wildly different across runs. Suggests runs are "
                "not directly comparable — check that the same data window and "
                "parameters are used across all MC iterations.",
            ))

    # --- 7. NaN / inf in critical fields -------------------------------
    critical_cols = ["result_value", "result_pct", "duration_minutes",
                     "time_of_close_s", "time_of_open_s"]
    nan_count = trades[critical_cols].isna().sum().sum()
    inf_count = np.isinf(trades[critical_cols].to_numpy()).sum()
    if nan_count == 0 and inf_count == 0:
        checks.append(HealthCheck(
            "No NaN / inf in critical columns", "ok",
            "All numeric fields finite",
            "Any NaN or inf in result/duration/timestamp columns would propagate "
            "into Sharpe and other reductions, silently corrupting them.",
        ))
    else:
        checks.append(HealthCheck(
            "No NaN / inf in critical columns", "bad",
            f"{nan_count} NaNs, {inf_count} infs",
            "NaN/inf in the trade columns corrupts every aggregate metric. "
            "Fix at source before trusting any number on this dashboard.",
        ))

    return checks


def overall_status(checks: list[HealthCheck]) -> str:
    """ok if everything is ok; warn if any warn; bad if any bad."""
    statuses = {c.status for c in checks}
    if "bad" in statuses:
        return "bad"
    if "warn" in statuses:
        return "warn"
    return "ok"
