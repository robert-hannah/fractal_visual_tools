# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard
import re
from pathlib import Path

# Package
import pandas as pd

# Constants
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# The bundled sample dataset is the default so a fresh clone runs with no setup.
# Point at your own FRACTAL output with --trades-dir / --prices (see __main__.py).
SAMPLE_DIR = DATA_DIR / "sample"
TRADES_DIR = SAMPLE_DIR / "backtest_results"
PRICES_PATH = SAMPLE_DIR / "prices" / "BTCUSD_1_FULL.csv.gz"

# Both plain and gzipped CSVs are accepted; pandas infers compression from the suffix.
RUN_ID_RE = re.compile(r"^trades_(\d+)\.csv(?:\.gz)?$")


def discover_trade_files(trades_dir: Path = TRADES_DIR) -> list[tuple[int, Path]]:
    """Return [(run_id, path), ...] for every trades_*.csv[.gz] in trades_dir, sorted by run_id."""
    # Keyed by run_id so a directory holding both trades_0.csv and trades_0.csv.gz
    # yields one entry rather than loading the same run twice.
    by_run: dict[int, Path] = {}
    for path in sorted(trades_dir.glob("trades_*.csv*")):
        match = RUN_ID_RE.match(path.name)
        if not match:
            continue
        run_id = int(match.group(1))
        # Prefer the uncompressed file when both exist — it loads faster.
        if run_id not in by_run or path.suffix == ".csv":
            by_run[run_id] = path
    return sorted(by_run.items())


def load_trades(trades_dir: Path = TRADES_DIR) -> pd.DataFrame:
    """
    Load every trades_*.csv[.gz] into a single tidy DataFrame.

    Columns: run_id, uid, direction, size_value, result_value, result_pct,
             duration_minutes, time_of_close_s, time_of_open_s,
             close_time (datetime), open_time (datetime), win (bool)
    """
    files = discover_trade_files(trades_dir)
    if not files:
        raise FileNotFoundError(
            f"No trades_*.csv[.gz] files found in {trades_dir}\n"
            f"Pass --trades-dir to point at your own FRACTAL output, or omit it "
            f"to use the bundled sample dataset in {TRADES_DIR}"
        )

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
    Load 1-minute BTC OHLCV from a .csv or .csv.gz. Returns columns:
    timestamp (int s), datetime (UTC), open, high, low, close, volume, trades.

    Only `timestamp` and `close` are read by the dashboard; the remaining OHLCV
    columns are carried through untouched so the file stays a faithful record.
    """
    if not prices_path.exists():
        raise FileNotFoundError(
            f"Price file not found: {prices_path}\n"
            f"Pass --prices to point at your own file, or omit it to use the "
            f"bundled sample dataset in {PRICES_PATH}"
        )
    prices = pd.read_csv(prices_path)
    prices["datetime"] = pd.to_datetime(prices["timestamp"], unit="s", utc=True)
    prices.sort_values("timestamp", inplace=True, kind="mergesort")
    prices.reset_index(drop=True, inplace=True)
    return prices
