# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser — launcher
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard
import argparse
from pathlib import Path

# Local
from backtest_result_visualiser.app.app import create_app
from backtest_result_visualiser.core.loader import PRICES_PATH, TRADES_DIR


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m backtest_result_visualiser",
        description=(
            "Dashboard for analysing Monte Carlo runs of the FRACTAL trading "
            "framework. With no arguments it runs against the bundled sample "
            "dataset, so a fresh clone works out of the box."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "examples:\n"
            "  python -m backtest_result_visualiser\n"
            "  python -m backtest_result_visualiser --trades-dir data/backtest_results \\\n"
            "      --prices data/prices/BTCUSD_1_FULL.csv\n"
        ),
    )
    parser.add_argument(
        "--trades-dir",
        type=Path,
        default=TRADES_DIR,
        metavar="DIR",
        help="directory of trades_<N>.csv[.gz] files (default: bundled sample)",
    )
    parser.add_argument(
        "--prices",
        type=Path,
        default=PRICES_PATH,
        metavar="FILE",
        help="1-minute OHLCV .csv or .csv.gz (default: bundled sample)",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="bind address — 127.0.0.1 is this machine only (default: %(default)s)",
    )
    parser.add_argument(
        "--port", type=int, default=8050, help="port to serve on (default: %(default)s)"
    )
    parser.add_argument(
        "--debug", action="store_true", help="enable Dash debug mode and hot reload"
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    app = create_app(trades_dir=args.trades_dir, prices_path=args.prices)
    app.run(debug=args.debug, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
