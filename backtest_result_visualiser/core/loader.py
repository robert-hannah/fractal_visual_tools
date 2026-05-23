# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
import re
from pathlib import Path

# Package
import pandas as pd

# Constants
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
TRADES_DIR = DATA_DIR / "backtest_results"
PRICES_PATH = DATA_DIR / "prices" / "BTCUSD_1_FULL.csv"

RUN_ID_RE = re.compile(r"trades_(\d+)\.csv$")


def discover_trade_files(trades_dir: Path = TRADES_DIR) -> list[tuple[int, Path]]:
    """Return [(run_id, path), ...] for every trades_*.csv in trades_dir, sorted by run_id."""
    pairs: list[tuple[int, Path]] = []
    for path in trades_dir.glob("trades_*.csv"):
        match = RUN_ID_RE.search(path.name)
        if match:
            pairs.append((int(match.group(1)), path))
    pairs.sort(key=lambda p: p[0])
    return pairs


def load_trades(trades_dir: Path = TRADES_DIR) -> pd.DataFrame:
    """
    Load every trades_*.csv into a single tidy DataFrame.

    Columns: run_id, uid, direction, size_value, result_value, result_pct,
             duration_minutes, time_of_close_s, time_of_open_s,
             close_time (datetime), open_time (datetime), win (bool)
    """
    files = discover_trade_files(trades_dir)
    if not files:
        raise FileNotFoundError(f"No trades_*.csv found in {trades_dir}")

    frames = []
    for run_id, path in files:
        df = pd.read_csv(path)
        df.insert(0, "run_id", run_id)
        frames.append(df)
    trades = pd.concat(frames, ignore_index=True)

    # Direction as category saves a lot of memory across 15M rows
    trades["direction"] = trades["direction"].astype("category")

    # Reconstruct open time from close - duration
    trades["time_of_open_s"] = (
        trades["time_of_close_s"] - trades["duration_minutes"] * 60
    ).astype("int64")

    trades["close_time"] = pd.to_datetime(trades["time_of_close_s"], unit="s", utc=True)
    trades["open_time"] = pd.to_datetime(trades["time_of_open_s"], unit="s", utc=True)
    trades["win"] = trades["result_value"] > 0

    # Stable order per run by close time — equity reconstruction depends on it
    trades.sort_values(["run_id", "time_of_close_s"], inplace=True, kind="mergesort")
    trades.reset_index(drop=True, inplace=True)
    return trades


def load_prices(prices_path: Path = PRICES_PATH) -> pd.DataFrame:
    """
    Load 1-minute BTC OHLCV. Returns columns:
    timestamp (int s), datetime (UTC), open, high, low, close, volume, trades.
    """
    if not prices_path.exists():
        raise FileNotFoundError(f"Price file not found: {prices_path}")
    prices = pd.read_csv(prices_path)
    prices["datetime"] = pd.to_datetime(prices["timestamp"], unit="s", utc=True)
    prices.sort_values("timestamp", inplace=True, kind="mergesort")
    prices.reset_index(drop=True, inplace=True)
    return prices
