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

# Local
from backtest_result_visualiser.core.equity import STARTING_BALANCE

# Constants
TRADING_DAYS_PER_YEAR = 365  # crypto trades 24/7
MINUTES_PER_DAY = 60 * 24


# ----------------------------------------------------------------------- helpers


def _safe_div(num: float, denom: float, default: float = 0.0) -> float:
    return float(num / denom) if denom not in (0, 0.0) and not np.isnan(denom) else default


def _max_consecutive(series: pd.Series, condition_value: bool) -> int:
    """Longest run of `condition_value` in a boolean Series."""
    if series.empty:
        return 0
    # Group consecutive identical values; count the longest matching group
    groups = (series != series.shift()).cumsum()
    sizes = series.groupby(groups).agg(["first", "size"])
    matching = sizes.loc[sizes["first"] == condition_value, "size"]
    return int(matching.max()) if not matching.empty else 0


def _newey_west_std(returns: np.ndarray, lag: int | None = None) -> float:
    """
    Newey-West standard error of the mean for a serially correlated return series.

    Uses the Bartlett (triangular) kernel with bandwidth `lag` (default
    floor(N^(1/3))). When returns are i.i.d. this reduces to the ordinary
    s.d./sqrt(N). When returns are positively autocorrelated it is larger,
    which is what we want — Sharpe computed from it will be smaller and
    more honest.
    """
    n = len(returns)
    if n < 4:
        return 0.0
    if lag is None:
        lag = max(1, int(np.floor(n ** (1.0 / 3.0))))
    centred = returns - returns.mean()
    # gamma_0 = variance; gamma_k = autocovariance at lag k
    gamma_0 = float((centred * centred).mean())
    variance = gamma_0
    for k in range(1, lag + 1):
        weight = 1.0 - k / (lag + 1.0)
        gamma_k = float((centred[k:] * centred[:-k]).mean())
        variance += 2.0 * weight * gamma_k
    variance = max(variance, 0.0)  # negative-definite long-run var → floor at 0
    return float(np.sqrt(variance / n))


# --------------------------------------------------------------- per-run metrics


def compute_run_metrics(run_trades: pd.DataFrame, equity_curve: pd.Series) -> dict[str, float]:
    """
    Scalar metrics for a single run. Expects a slice of trades for one run_id
    (sorted by close time) and that run's daily equity Series.
    """
    if run_trades.empty:
        return _empty_run_metrics()

    results = run_trades["result_value"].to_numpy()
    pcts = run_trades["result_pct"].to_numpy()
    durations = run_trades["duration_minutes"].to_numpy()

    longs = run_trades["direction"] == "Long"
    shorts = run_trades["direction"] == "Short"
    wins_mask = results > 0
    losses_mask = results < 0
    n = len(run_trades)

    wins = results[wins_mask]
    losses = results[losses_mask]
    win_pcts = pcts[wins_mask]
    loss_pcts = pcts[losses_mask]

    # Time between trades (close-to-next-close, in minutes)
    gap_minutes = np.diff(run_trades["time_of_close_s"].to_numpy()) / 60.0
    backtest_span_minutes = (
        run_trades["time_of_close_s"].iloc[-1] - run_trades["time_of_open_s"].iloc[0]
    ) / 60.0

    # Risk-adjusted: derive from the daily equity curve
    daily_returns = equity_curve.pct_change().dropna()
    mean_r = daily_returns.mean() if len(daily_returns) else 0.0
    std_r = daily_returns.std() if len(daily_returns) else 0.0
    downside_r = daily_returns[daily_returns < 0]
    downside_std = downside_r.std() if len(downside_r) else 0.0

    sharpe = _safe_div(mean_r, std_r) * np.sqrt(TRADING_DAYS_PER_YEAR) if std_r else 0.0
    sortino = (
        _safe_div(mean_r, downside_std) * np.sqrt(TRADING_DAYS_PER_YEAR)
        if downside_std
        else 0.0
    )

    # Per-trade Sharpe: more representative for high-frequency strategies.
    # Annualisation factor: how many trades per year on this run's cadence.
    pct_returns = pcts / 100.0  # result_pct is in % units
    pt_mean = float(pct_returns.mean()) if len(pct_returns) else 0.0
    pt_std = float(pct_returns.std(ddof=1)) if len(pct_returns) > 1 else 0.0
    trades_per_year = _safe_div(
        len(pct_returns) * 60 * 24 * 365, max(backtest_span_minutes, 1)
    )
    per_trade_sharpe = (
        pt_mean / pt_std * np.sqrt(trades_per_year) if pt_std else 0.0
    )

    # Newey-West adjusted Sharpe — accounts for autocorrelation in trade returns
    nw_sem = _newey_west_std(pct_returns) if len(pct_returns) > 3 else 0.0
    # Recover an annualised Sharpe-style number: mean / (NW_sem * sqrt(N)) * sqrt(trades_per_year)
    # Equivalent to: mean / NW_std * sqrt(trades_per_year), where NW_std = NW_sem * sqrt(N)
    nw_std = nw_sem * np.sqrt(len(pct_returns)) if nw_sem > 0 else 0.0
    nw_sharpe = (
        pt_mean / nw_std * np.sqrt(trades_per_year) if nw_std else 0.0
    )

    # Drawdown stats
    running_peak = equity_curve.cummax()
    dd = (equity_curve - running_peak) / running_peak
    max_dd_pct = float(dd.min()) * 100.0 if len(dd) else 0.0

    final_balance = float(equity_curve.iloc[-1]) if len(equity_curve) else STARTING_BALANCE
    total_return_pct = (final_balance / STARTING_BALANCE - 1.0) * 100.0
    calmar = _safe_div(total_return_pct, abs(max_dd_pct))

    # Profit factor
    gross_profit = float(wins.sum()) if len(wins) else 0.0
    gross_loss = float(-losses.sum()) if len(losses) else 0.0
    profit_factor = _safe_div(gross_profit, gross_loss, default=np.inf if gross_profit > 0 else 0.0)

    # Time-in-market = sum of durations / span
    time_in_market_pct = _safe_div(durations.sum(), backtest_span_minutes) * 100.0

    # Recovery factor = total return / max drawdown
    recovery = _safe_div(total_return_pct, abs(max_dd_pct))

    # Ulcer index = RMS of drawdown
    ulcer = float(np.sqrt(np.mean(dd.to_numpy() ** 2))) * 100.0 if len(dd) else 0.0

    win_rate = _safe_div(wins_mask.sum(), n)
    avg_win = float(wins.mean()) if len(wins) else 0.0
    avg_loss = float(losses.mean()) if len(losses) else 0.0
    expectancy = win_rate * avg_win + (1 - win_rate) * avg_loss

    return {
        # Counts
        "total_trades": int(n),
        "long_trades": int(longs.sum()),
        "short_trades": int(shorts.sum()),
        "long_short_ratio": _safe_div(longs.sum(), shorts.sum(), default=np.inf),
        # Outcomes
        "win_rate": win_rate * 100.0,
        "loss_rate": _safe_div(losses_mask.sum(), n) * 100.0,
        "profit_factor": profit_factor,
        "expectancy": expectancy,
        # Returns ($)
        "avg_win_value": avg_win,
        "avg_loss_value": avg_loss,
        "best_trade_value": float(results.max()) if n else 0.0,
        "worst_trade_value": float(results.min()) if n else 0.0,
        # Returns (%)
        "avg_win_pct": float(win_pcts.mean()) if len(win_pcts) else 0.0,
        "avg_loss_pct": float(loss_pcts.mean()) if len(loss_pcts) else 0.0,
        "best_trade_pct": float(pcts.max()) if n else 0.0,
        "worst_trade_pct": float(pcts.min()) if n else 0.0,
        # Duration (minutes)
        "avg_hold_minutes": float(durations.mean()),
        "median_hold_minutes": float(np.median(durations)),
        "longest_hold_minutes": float(durations.max()),
        "shortest_hold_minutes": float(durations.min()),
        # Cadence
        "avg_gap_minutes": float(gap_minutes.mean()) if len(gap_minutes) else 0.0,
        "longest_gap_minutes": float(gap_minutes.max()) if len(gap_minutes) else 0.0,
        "trades_per_day": _safe_div(n * MINUTES_PER_DAY, backtest_span_minutes),
        "time_in_market_pct": time_in_market_pct,
        # Streaks
        "max_consecutive_wins": _max_consecutive(pd.Series(wins_mask), True),
        "max_consecutive_losses": _max_consecutive(pd.Series(losses_mask), True),
        # Aggregate performance
        "total_return_pct": total_return_pct,
        "final_balance": final_balance,
        "max_drawdown_pct": max_dd_pct,
        # Risk-adjusted
        "sharpe": float(sharpe),
        "per_trade_sharpe": float(per_trade_sharpe),
        "nw_sharpe": float(nw_sharpe),
        "sortino": float(sortino),
        "calmar": float(calmar),
        "recovery_factor": float(recovery),
        "ulcer_index": float(ulcer),
        # Long/short breakdown
        "long_win_rate": _safe_div(((longs) & (wins_mask)).sum(), longs.sum()) * 100.0,
        "short_win_rate": _safe_div(((shorts) & (wins_mask)).sum(), shorts.sum()) * 100.0,
        "long_avg_return_value": float(results[longs].mean()) if longs.sum() else 0.0,
        "short_avg_return_value": float(results[shorts].mean()) if shorts.sum() else 0.0,
    }


def _empty_run_metrics() -> dict[str, float]:
    keys = [
        "total_trades", "long_trades", "short_trades", "long_short_ratio",
        "win_rate", "loss_rate", "profit_factor", "expectancy",
        "avg_win_value", "avg_loss_value", "best_trade_value", "worst_trade_value",
        "avg_win_pct", "avg_loss_pct", "best_trade_pct", "worst_trade_pct",
        "avg_hold_minutes", "median_hold_minutes", "longest_hold_minutes", "shortest_hold_minutes",
        "avg_gap_minutes", "longest_gap_minutes", "trades_per_day", "time_in_market_pct",
        "max_consecutive_wins", "max_consecutive_losses",
        "total_return_pct", "final_balance", "max_drawdown_pct",
        "sharpe", "per_trade_sharpe", "nw_sharpe", "sortino", "calmar",
        "recovery_factor", "ulcer_index",
        "long_win_rate", "short_win_rate", "long_avg_return_value", "short_avg_return_value",
    ]
    return {k: 0.0 for k in keys}


def compute_all_run_metrics(
    trades: pd.DataFrame, equity_matrix: pd.DataFrame
) -> pd.DataFrame:
    """One row per run_id, columns = the metric keys from compute_run_metrics."""
    rows = []
    for run_id, group in trades.groupby("run_id", observed=True, sort=True):
        equity = (
            equity_matrix[run_id]
            if run_id in equity_matrix.columns
            else pd.Series(dtype="float64")
        )
        rows.append({"run_id": run_id, **compute_run_metrics(group, equity)})
    return pd.DataFrame(rows).set_index("run_id")
