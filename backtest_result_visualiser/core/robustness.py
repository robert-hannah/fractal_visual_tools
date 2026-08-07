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
TRADING_DAYS_PER_YEAR = 365


# ---------------------------------------------------------------- Lorenz curve

def lorenz_curve(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """
    Lorenz-curve coordinates for a set of values. We rank by *absolute* P&L
    so wins and losses both contribute to "concentration of impact".

    Returns:
      cum_share_of_trades (0..1), cum_share_of_abs_pnl (0..1)
    """
    if len(values) == 0:
        return np.array([0.0, 1.0]), np.array([0.0, 1.0])

    abs_vals = np.sort(np.abs(values))
    total = abs_vals.sum()
    if total == 0:
        return np.linspace(0, 1, len(values) + 1), np.linspace(0, 1, len(values) + 1)

    cum_pnl = np.concatenate([[0], np.cumsum(abs_vals)]) / total
    cum_trades = np.linspace(0, 1, len(abs_vals) + 1)
    return cum_trades, cum_pnl


def gini_coefficient(values: np.ndarray) -> float:
    """
    Gini coefficient of |values|. 0 = perfectly even contribution; 1 = a single
    trade accounts for everything. Trading strategies usually sit in 0.5–0.9.
    """
    if len(values) == 0:
        return 0.0
    abs_vals = np.sort(np.abs(values))
    n = len(abs_vals)
    total = abs_vals.sum()
    if total == 0:
        return 0.0
    indexes = np.arange(1, n + 1)
    return float((2 * (indexes * abs_vals).sum() / (n * total)) - (n + 1) / n)


def top_n_pct_contribution(values: np.ndarray, top_pct: float) -> float:
    """
    Fraction of total |P&L| contributed by the top `top_pct` × N trades.
    e.g. top_n_pct_contribution(arr, 0.05) -> share from top 5% of trades.
    """
    if len(values) == 0:
        return 0.0
    abs_vals = np.abs(values)
    total = abs_vals.sum()
    if total == 0:
        return 0.0
    n_top = max(1, int(np.ceil(len(values) * top_pct)))
    top = np.sort(abs_vals)[-n_top:]
    return float(top.sum() / total)


# ---------------------------------------------------------------- Null baseline

def random_null_strategy(
    run_trades: pd.DataFrame,
    prices: pd.DataFrame,
    rng_seed: int,
    starting_balance: float = STARTING_BALANCE,
) -> dict:
    """
    Synthetic strategy with the SAME trade count, duration distribution and
    long/short ratio as `run_trades` — but entry times chosen uniformly at
    random over the backtest window. P&L of each synthetic trade is computed
    from real price movements: (close_price - entry_price) / entry_price *
    size_value * direction_sign.

    Returns dict with: total_return_pct, sharpe, final_balance, max_drawdown_pct.
    """
    rng = np.random.default_rng(rng_seed)
    n = len(run_trades)
    if n == 0:
        return {"total_return_pct": 0.0, "sharpe": 0.0,
                "final_balance": starting_balance, "max_drawdown_pct": 0.0}

    px = prices.set_index("timestamp")["close"]
    ts_min = int(prices["timestamp"].min())
    ts_max = int(prices["timestamp"].max())

    durations = run_trades["duration_minutes"].to_numpy()
    sizes = run_trades["size_value"].to_numpy()
    direction_signs = np.where(run_trades["direction"] == "Long", 1.0, -1.0)
    # Permute the signs so order of longs/shorts is also randomised
    rng.shuffle(direction_signs)

    # Random open timestamps such that the trade still fits in the price window
    max_starts = ts_max - durations.astype("int64") * 60
    max_starts = np.maximum(max_starts, ts_min + 60)
    rand_floats = rng.random(n)
    open_ts = (ts_min + (rand_floats * (max_starts - ts_min)).astype("int64"))
    # Snap to minute boundaries
    open_ts = (open_ts // 60) * 60
    close_ts = open_ts + durations.astype("int64") * 60

    # Look up entry and close prices
    px_arr = px.to_numpy()
    px_ts = px.index.to_numpy()
    # binary search for nearest minute (ffill on missing)
    entry_idx = np.searchsorted(px_ts, open_ts, side="right") - 1
    close_idx = np.searchsorted(px_ts, close_ts, side="right") - 1
    entry_idx = np.clip(entry_idx, 0, len(px_arr) - 1)
    close_idx = np.clip(close_idx, 0, len(px_arr) - 1)

    entry_prices = px_arr[entry_idx]
    close_prices = px_arr[close_idx]

    pct_move = (close_prices - entry_prices) / entry_prices
    pnl = sizes * pct_move * direction_signs

    # Build a daily equity curve out of the synthetic trades
    close_dt = pd.to_datetime(close_ts, unit="s", utc=True)
    daily_pnl = pd.Series(pnl, index=close_dt).groupby(close_dt.floor("D")).sum()
    full_range = pd.date_range(daily_pnl.index.min(), daily_pnl.index.max(),
                               freq="D", tz="UTC")
    equity = (daily_pnl.reindex(full_range, fill_value=0.0).cumsum() + starting_balance)

    daily_returns = equity.pct_change().dropna()
    mean_r = float(daily_returns.mean()) if len(daily_returns) else 0.0
    std_r = float(daily_returns.std()) if len(daily_returns) else 0.0
    sharpe = (mean_r / std_r * np.sqrt(TRADING_DAYS_PER_YEAR)) if std_r else 0.0

    peak = equity.cummax()
    dd = ((equity - peak) / peak)
    max_dd_pct = float(dd.min()) * 100.0 if len(dd) else 0.0

    final = float(equity.iloc[-1]) if len(equity) else starting_balance
    total_return_pct = (final / starting_balance - 1.0) * 100.0

    return {
        "total_return_pct": total_return_pct,
        "sharpe": float(sharpe),
        "final_balance": final,
        "max_drawdown_pct": max_dd_pct,
    }


def null_distribution(
    run_trades: pd.DataFrame,
    prices: pd.DataFrame,
    n_samples: int = 200,
    starting_balance: float = STARTING_BALANCE,
) -> pd.DataFrame:
    """Run `n_samples` random-null simulations, return one row per sample."""
    rows = [
        random_null_strategy(run_trades, prices, rng_seed=i,
                             starting_balance=starting_balance)
        for i in range(n_samples)
    ]
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- Alpha test

def alpha_bootstrap_test(
    strategy_daily_returns: pd.Series,
    hodl_daily_returns: pd.Series,
    n_bootstrap: int = 5_000,
    rng_seed: int = 0,
) -> dict:
    """
    Paired bootstrap test of H0: mean(strategy - HODL) ≤ 0.

    Resamples the daily excess-return series with replacement `n_bootstrap`
    times. Returns:
      {
        "observed_mean_excess": float,           # daily mean
        "p_value": float,                        # one-sided P(true alpha ≤ 0)
        "ci_low_95": float, "ci_high_95": float,
        "n_obs": int,
        "verdict": "convincing" | "suggestive" | "no edge",
      }
    """
    aligned = pd.concat([strategy_daily_returns, hodl_daily_returns],
                        axis=1, join="inner").dropna()
    aligned.columns = ["s", "b"]
    excess = (aligned["s"] - aligned["b"]).to_numpy()
    n = len(excess)
    if n < 10:
        return {"observed_mean_excess": 0.0, "p_value": 1.0, "ci_low_95": 0.0,
                "ci_high_95": 0.0, "n_obs": n, "verdict": "no edge"}

    rng = np.random.default_rng(rng_seed)
    observed = float(excess.mean())
    # Centre under the null (mean=0) then resample
    centred = excess - observed
    boot_means = rng.choice(centred, size=(n_bootstrap, n), replace=True).mean(axis=1)
    p_value = float((boot_means >= observed).mean()) if observed > 0 else 1.0

    # Naive 95% CI from the (non-centred) sample distribution
    boot_obs = rng.choice(excess, size=(n_bootstrap, n), replace=True).mean(axis=1)
    ci_low = float(np.percentile(boot_obs, 2.5))
    ci_high = float(np.percentile(boot_obs, 97.5))

    if p_value < 0.05 and ci_low > 0:
        verdict = "convincing"
    elif p_value < 0.10:
        verdict = "suggestive"
    else:
        verdict = "no edge"

    return {
        "observed_mean_excess": observed,
        "p_value": p_value,
        "ci_low_95": ci_low,
        "ci_high_95": ci_high,
        "n_obs": n,
        "verdict": verdict,
    }
