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


def metric_distribution(metrics: pd.DataFrame, metric_key: str) -> np.ndarray:
    """Return the cross-run distribution for a given metric as a numpy array."""
    if metric_key not in metrics.columns:
        return np.array([])
    return metrics[metric_key].to_numpy()


# Metrics that anchor the "overall convergence" score on the Overview tab.
HEADLINE_METRICS_FOR_CONVERGENCE: tuple[tuple[str, str], ...] = (
    ("sharpe", "Sharpe"),
    ("sortino", "Sortino"),
    ("win_rate", "Win rate"),
    ("total_return_pct", "Total return"),
    ("max_drawdown_pct", "Max drawdown"),
)

# SEM / |mean| thresholds. < LOWER → score 1.0; > UPPER → score 0.0; linear in between.
_CONVERGENCE_LOWER = 0.005   # 0.5%
_CONVERGENCE_UPPER = 0.05    # 5%


def _confidence_from_sem_ratio(sem_ratio: float) -> float:
    """Map SEM/|mean| to a 0-1 confidence score."""
    if not np.isfinite(sem_ratio):
        return 0.0
    if sem_ratio <= _CONVERGENCE_LOWER:
        return 1.0
    if sem_ratio >= _CONVERGENCE_UPPER:
        return 0.0
    return float((_CONVERGENCE_UPPER - sem_ratio) / (_CONVERGENCE_UPPER - _CONVERGENCE_LOWER))


def convergence_summary(metrics: pd.DataFrame) -> dict:
    """
    Compute per-headline-metric convergence scores and an overall %.

    Returns:
      {
        "overall_pct": float,
        "verdict": "Converged" | "Stabilising" | "Not converged",
        "verdict_class": "ok" | "warn" | "bad",
        "per_metric": [
          {"key": str, "label": str, "score_pct": float, "sem_ratio": float,
           "mean": float, "n": int},
          ...
        ],
        "n_runs": int,
      }
    """
    rows = []
    clean = metrics.replace([np.inf, -np.inf], np.nan)
    n_runs = len(clean)

    for key, label in HEADLINE_METRICS_FOR_CONVERGENCE:
        if key not in clean.columns:
            continue
        series = clean[key].dropna().to_numpy()
        if len(series) < 2:
            continue
        mean_v = float(series.mean())
        sem = float(series.std(ddof=1) / np.sqrt(len(series)))
        sem_ratio = sem / max(abs(mean_v), 1e-9)
        score = _confidence_from_sem_ratio(sem_ratio)
        rows.append({
            "key": key, "label": label,
            "score_pct": score * 100.0,
            "sem_ratio": sem_ratio,
            "mean": mean_v,
            "n": int(len(series)),
        })

    overall = float(np.mean([r["score_pct"] for r in rows])) if rows else 0.0
    if overall >= 80:
        verdict, klass = "Converged", "ok"
    elif overall >= 50:
        verdict, klass = "Stabilising", "warn"
    else:
        verdict, klass = "Not converged", "bad"

    return {
        "overall_pct": overall,
        "verdict": verdict,
        "verdict_class": klass,
        "per_metric": rows,
        "n_runs": n_runs,
    }


def convergence_trace(
    metrics: pd.DataFrame, metric_key: str
) -> pd.DataFrame:
    """
    Running aggregates of `metric_key` over increasing N (number of runs included).

    Columns: n, median, p25, p75, mean, sem.
    """
    series = metrics[metric_key].to_numpy()
    n_runs = len(series)
    rows = []
    for n in range(1, n_runs + 1):
        window = series[:n]
        rows.append({
            "n": n,
            "median": float(np.median(window)),
            "p25": float(np.percentile(window, 25)),
            "p75": float(np.percentile(window, 75)),
            "mean": float(window.mean()),
            "sem": float(window.std(ddof=1) / np.sqrt(n)) if n > 1 else 0.0,
        })
    return pd.DataFrame(rows)


def trade_density_heatmap(
    trades: pd.DataFrame,
    n_time_bins: int = 200,
) -> pd.DataFrame:
    """
    2-D density of trades over time across runs.

    Returns a DataFrame indexed by time-bin centre, columns = run_id,
    values = trade count in that bin for that run. Useful for an aggregated
    timeline heatmap when individual markers would be unreadable.
    """
    if trades.empty:
        return pd.DataFrame()

    t_min = trades["time_of_close_s"].min()
    t_max = trades["time_of_close_s"].max()
    bin_edges = np.linspace(t_min, t_max, n_time_bins + 1)

    # Vectorised binning per run via pivot
    trades_local = trades[["run_id", "time_of_close_s"]].copy()
    trades_local["bin"] = np.digitize(trades_local["time_of_close_s"], bin_edges) - 1
    trades_local["bin"] = trades_local["bin"].clip(0, n_time_bins - 1)

    pivot = (
        trades_local.groupby(["bin", "run_id"], observed=True)
        .size()
        .unstack("run_id", fill_value=0)
    )
    bin_centres_s = (bin_edges[:-1] + bin_edges[1:]) / 2
    pivot.index = pd.to_datetime(bin_centres_s[pivot.index], unit="s", utc=True)
    pivot.index.name = "time"
    return pivot
