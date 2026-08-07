# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard
import time
from functools import cached_property
from pathlib import Path

# Package
import pandas as pd

# Local
from backtest_result_visualiser.core.aggregates import trade_density_heatmap
from backtest_result_visualiser.core.benchmark import buy_and_hold_curve
from backtest_result_visualiser.core.equity import (
    STARTING_BALANCE,
    build_daily_equity_matrix,
    build_mtm_equity_matrix,
    drawdown_matrix,
    percentile_bands,
)
from backtest_result_visualiser.core.integrity import run_health_checks
from backtest_result_visualiser.core.loader import (
    PRICES_PATH,
    TRADES_DIR,
    load_prices,
    load_trades,
)
from backtest_result_visualiser.core.metrics import compute_all_run_metrics
from backtest_result_visualiser.core.regime import (
    classify_regimes,
    daily_price_with_smas,
    label_trades_with_regime,
)


class DataStore:
    """
    Single source of truth for the dashboard.

    All expensive computations are cached_properties: the first read triggers
    the work, subsequent reads are free. The store is built once at app startup.
    """

    def __init__(
        self,
        starting_balance: float = STARTING_BALANCE,
        trades_dir: Path = TRADES_DIR,
        prices_path: Path = PRICES_PATH,
    ):
        self.starting_balance = starting_balance
        print(f"[DataStore] Loading trades from {trades_dir}")
        print(f"[DataStore] Loading prices from {prices_path}")
        t0 = time.perf_counter()
        self._trades = load_trades(trades_dir)
        self._prices = load_prices(prices_path)
        print(
            f"[DataStore] Loaded {len(self._trades):,} trades across "
            f"{self._trades['run_id'].nunique()} runs and "
            f"{len(self._prices):,} price candles in {time.perf_counter() - t0:.1f}s"
        )

    # ---------------------------------------------------------------- raw
    @property
    def trades(self) -> pd.DataFrame:
        return self._trades

    @property
    def prices(self) -> pd.DataFrame:
        return self._prices

    @property
    def run_ids(self) -> list[int]:
        return sorted(self._trades["run_id"].unique().tolist())

    @property
    def backtest_start(self) -> pd.Timestamp:
        return self._trades["open_time"].min()

    @property
    def backtest_end(self) -> pd.Timestamp:
        return self._trades["close_time"].max()

    # ---------------------------------------------------------------- equity
    @cached_property
    def equity_matrix(self) -> pd.DataFrame:
        print("[DataStore] Building equity matrix...")
        t0 = time.perf_counter()
        out = build_daily_equity_matrix(self._trades, self.starting_balance)
        print(f"[DataStore] Equity matrix {out.shape} in {time.perf_counter() - t0:.1f}s")
        return out

    @cached_property
    def equity_percentiles(self) -> pd.DataFrame:
        return percentile_bands(self.equity_matrix)

    @cached_property
    def drawdown(self) -> pd.DataFrame:
        return drawdown_matrix(self.equity_matrix)

    @cached_property
    def mtm_equity_matrix(self) -> pd.DataFrame:
        print("[DataStore] Building MTM equity matrix...")
        t0 = time.perf_counter()
        out = build_mtm_equity_matrix(self._trades, self._prices, self.starting_balance)
        print(f"[DataStore] MTM equity matrix {out.shape} in {time.perf_counter() - t0:.1f}s")
        return out

    @cached_property
    def mtm_drawdown(self) -> pd.DataFrame:
        return drawdown_matrix(self.mtm_equity_matrix)

    # ---------------------------------------------------------------- regime
    @cached_property
    def daily_prices_with_smas(self) -> pd.DataFrame:
        return daily_price_with_smas(self._prices)

    @cached_property
    def regime_series(self) -> pd.Series:
        return classify_regimes(self.daily_prices_with_smas)

    @cached_property
    def trades_with_regime(self) -> pd.DataFrame:
        print("[DataStore] Labelling trades with regime...")
        t0 = time.perf_counter()
        out = label_trades_with_regime(self._trades, self.regime_series)
        print(f"[DataStore] Regime labels in {time.perf_counter() - t0:.1f}s")
        return out

    # ---------------------------------------------------------------- health
    @cached_property
    def health_checks(self):
        return run_health_checks(self._trades, self._prices)

    # ---------------------------------------------------------------- metrics
    @cached_property
    def metrics(self) -> pd.DataFrame:
        print("[DataStore] Computing per-run metrics...")
        t0 = time.perf_counter()
        out = compute_all_run_metrics(self._trades, self.equity_matrix)
        print(f"[DataStore] Metrics {out.shape} in {time.perf_counter() - t0:.1f}s")
        return out

    # ---------------------------------------------------------------- benchmark
    @cached_property
    def buy_hold_curve(self) -> pd.Series:
        return buy_and_hold_curve(
            self._prices, self.backtest_start, self.backtest_end, self.starting_balance
        )

    @cached_property
    def buy_hold_daily_returns(self) -> pd.Series:
        return self.buy_hold_curve.pct_change().dropna()

    # ---------------------------------------------------------------- timeline
    @cached_property
    def trade_density(self) -> pd.DataFrame:
        return trade_density_heatmap(self._trades, n_time_bins=200)

    # ---------------------------------------------------------------- accessors
    def run_trades(self, run_id: int) -> pd.DataFrame:
        return self._trades[self._trades["run_id"] == run_id]

    def run_equity(self, run_id: int) -> pd.Series:
        return self.equity_matrix[run_id] if run_id in self.equity_matrix.columns else pd.Series(dtype="float64")


# Module-level singleton; lazily constructed
_STORE: DataStore | None = None


def get_store(
    trades_dir: Path = TRADES_DIR,
    prices_path: Path = PRICES_PATH,
) -> DataStore:
    global _STORE
    if _STORE is None:
        _STORE = DataStore(trades_dir=trades_dir, prices_path=prices_path)
    return _STORE
