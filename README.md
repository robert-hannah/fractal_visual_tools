<p align="center">
  <img src="backtest_result_visualiser/FRACTAL_logo.png" alt="FRACTAL" width="180">
</p>

<h1 align="center">FRACTAL Visual Tools</h1>

<p align="center">
  Visualisation and analysis tooling for the FRACTAL automated crypto trading framework.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.12+-blue.svg" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/license-Apache%202.0-green.svg" alt="Apache 2.0">
</p>

---

## What this is

**FRACTAL** (Future-Ready Autonomous Crypto Trading Agent Laboratory) is an
automated crypto trading framework. This repository is its visualisation
submodule — the tools used to *look at* what FRACTAL produces, kept in their
own repo so they can be developed, versioned and read independently of the
trading engine.

It contains two tools:

| Tool | What it does | Stack |
|---|---|---|
| **[Backtest Result Visualiser](backtest_result_visualiser/README.md)** | Web dashboard for analysing Monte Carlo backtest runs — equity, drawdown, Sharpe variants, regime breakdown, robustness against a random null, and convergence diagnostics. | Dash + Plotly |
| **[Real-Time Visualiser](real_time_visualiser/README.md)** | Desktop candle chart with live trade overlays, indicator widgets and an account panel, for watching a strategy run. | pygame |

The trading engine itself is **not** in this repository. These tools read
FRACTAL's *output* (CSV trade logs and OHLCV price data), so they are usable
against any backtester that can emit the documented schema — see
[the data model](backtest_result_visualiser/README.md#data-model).

> **This is a research and analysis tool, not financial advice.** Nothing here
> is a claim about future trading performance. Backtests overstate real-world
> results for well-understood reasons, several of which this dashboard exists
> specifically to surface.

---

## Quickstart

Requires **Python 3.12+**.

```bash
git clone https://github.com/robert-hannah/fractal_visual_tools.git
cd fractal_visual_tools

./GenerateVenv.sh          # creates venv/ and installs dependencies
source venv/bin/activate

python -m backtest_result_visualiser
```

Open <http://127.0.0.1:8050/> in a browser. `Ctrl+C` to stop.

With no arguments the dashboard runs against the **bundled sample dataset**, so
a fresh clone works with no setup. First load takes ~10–20 s while the sample
is loaded and pre-aggregated.

### Running against your own data

```bash
python -m backtest_result_visualiser \
    --trades-dir /path/to/backtest_results \
    --prices     /path/to/BTCUSD_1_FULL.csv
```

Both plain `.csv` and gzipped `.csv.gz` are accepted. `python -m
backtest_result_visualiser --help` lists every option, including `--host` and
`--port`.

> The default bind address is `127.0.0.1` — this machine only. Passing
> `--host 0.0.0.0` exposes the dashboard to your whole network; there is no
> authentication, so don't do that on untrusted wifi.

---

## Sample dataset

`backtest_result_visualiser/data/sample/` holds a real, complete slice of
FRACTAL output so the dashboard is runnable and its numbers are honest:

```
data/sample/
├── prices/BTCUSD_1_FULL.csv.gz            # BTCUSD 1-minute OHLCV, 2022-01-01 → 2023-12-31
└── backtest_results/trades_0..4.csv.gz    # 5 complete Monte Carlo runs, ~153k trades each
```

Runs are included **whole**. Trades are never subset within a run, because
truncating a run would falsify its equity curve and every metric derived from
it. The full price range is kept because the regime classifier needs 200 days
of lead-in for its SMA-200, and buy-and-hold comparison needs to span the
entire trade window.

---

## Repository layout

```
fractal_visual_tools/
├── backtest_result_visualiser/     Dash dashboard (see its README)
│   ├── core/                       framework-agnostic data layer
│   ├── app/                        Dash app, tabs, components, theme
│   └── data/sample/                bundled sample dataset
├── real_time_visualiser/           pygame live chart (see its README)
│   ├── widgets/                    composable UI widgets
│   ├── internal_types/             Candle, Trade, AccountData, ...
│   └── utilities/                  colours, fonts, drawing helpers
├── GenerateVenv.sh                 venv bootstrap
├── pyproject.toml                  project metadata and dependencies
└── requirements.txt                pinned dependency versions
```

---

## Licence

Licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for
attribution and a note on the bundled market data.
