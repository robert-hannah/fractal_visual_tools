# FRACTAL · Backtest Result Visualiser

Web-based dashboard for analysing Monte Carlo runs of the FRACTAL automated
crypto trading framework. Built with Dash + Plotly, designed to support
**calibration of algorithms ahead of live deployment** — so the emphasis is on
honest numbers and robustness checks, not just "pretty backtest looks good".

---

## Running

```bash
./GenerateVenv.sh          # first time only — creates venv/ and installs deps
source venv/bin/activate

python -m backtest_result_visualiser
```

Open `http://127.0.0.1:8050/` in a browser. `Ctrl+C` in the terminal to stop.

With no arguments this runs against the **bundled sample dataset** (5 complete
runs, ~766 k trades), so a fresh clone works with no setup. Startup takes ~15 s,
almost all of it in the Robustness tab's null-baseline simulation.

### Against your own data

```bash
python -m backtest_result_visualiser \
    --trades-dir /path/to/backtest_results \
    --prices     /path/to/BTCUSD_1_FULL.csv
```

Both `.csv` and gzipped `.csv.gz` are accepted. Against a full 100-run dataset
(~15 M trades) expect a noticeably longer startup.

| Option | Default | Purpose |
|---|---|---|
| `--trades-dir` | bundled sample | directory of `trades_<N>.csv[.gz]` |
| `--prices` | bundled sample | 1-minute OHLCV `.csv` or `.csv.gz` |
| `--host` | `127.0.0.1` | bind address |
| `--port` | `8050` | port to serve on |
| `--debug` | off | Dash debug mode + hot reload |

> Bind address is `127.0.0.1` (this machine only). `--host 0.0.0.0` exposes the
> dashboard to your whole network and there is **no authentication** — do not
> do this on untrusted wifi.

---

## Data model

```
data/
├── prices/BTCUSD_1_FULL.csv              # 1-minute OHLCV, one row per minute
└── backtest_results/trades_<N>.csv        # one file per Monte Carlo run
```

A gzipped `.csv.gz` is accepted anywhere a `.csv` is, and is how the bundled
sample in `data/sample/` is stored. Of the price columns, only `timestamp` and
`close` are actually read; the rest are carried through untouched.

`trades_*.csv` columns (input):

| Column            | Meaning |
|-------------------|---------|
| `uid`             | Unique trade ID, e.g. `BTCUSD-L-12345` |
| `direction`       | `Long` or `Short` |
| `size_value`      | Position size in $ |
| `result_value`    | **Realised P&L in $, net of fees and slippage** (calibrated to Kraken) |
| `result_pct`      | Realised P&L as a percentage of size |
| `duration_minutes`| Holding time |
| `time_of_close_s` | Unix seconds when the position closed |

Open time is reconstructed as `time_of_close_s − duration_minutes × 60`.

---

## Methodological choices

These are decisions baked into the analysis. Worth being explicit about them
because each one is a possible source of "looks great in backtest, breaks in
production".

### Sizing
The visualiser computes equity as `cumsum(result_value) + $10,000`. This
assumes whatever position-sizing model FRACTAL used is *already reflected* in
`result_value` — i.e. when FRACTAL scales size with equity (planned), the
larger trades will appear as larger `result_value`s in the CSV and the curve
will compound naturally. **No size-scaling is applied at the dashboard layer.**

### Fees / slippage
`result_value` is reported as **net of all trading costs** (maker/taker fees,
slippage), calibrated to Kraken. The dashboard does **not** add any costs of
its own.

### Drawdown
Two notions exist in the dashboard:

1. **Closed-trade drawdown** (default for raw equity overlays) — drawdown of
   realised P&L only. Often understates real risk because it ignores
   unrealised losses on open positions.
2. **Mark-to-market drawdown** (MTM) — open positions are marked against the
   end-of-day BTC close. **This is the realistic risk view** and is what the
   Overview "Max Drawdown" tile reports.

### Sharpe ratio
Three flavours are reported, because each tells a slightly different story:

| Variant | Computed from | When it's the truth |
|---|---|---|
| **Daily Sharpe** | Daily equity changes | The conservative "what would a fund report" number. Days with no trades drag the denominator. |
| **Per-trade Sharpe** | The trade-return series | More representative of a high-frequency strategy. |
| **Newey-West Sharpe** | Per-trade returns with serial-correlation adjustment | The closest to "true" Sharpe when returns are autocorrelated. If this is meaningfully lower than the others, the strategy has positive autocorrelation (winning streaks beget more wins) and Sharpe is overstated. |

If the three agree, the headline Sharpe is robust. If they diverge, **trust
the lowest** when sizing your conviction.

### Convergence score (Overview)
For each headline metric (Sharpe, Sortino, win rate, total return, max DD)
we compute SEM ÷ |mean| across the runs. Score 100 % at ≤ 0.5 %, 0 % at ≥ 5 %,
linear in between. Overall = average across metrics.

* ≥ 80 % → **Converged** — running more iterations won't move the medians.
* 50–80 % → **Stabilising** — provisional, ~50 more iterations recommended.
* < 50 % → **Not converged** — single-run results are unreliable.

### Regime classification
Day-by-day, using **50-day and 200-day simple moving averages** of BTC close:

* **Bull** — close > SMA-200 *and* SMA-50 > SMA-200 (golden-cross regime)
* **Bear** — close < SMA-200 *and* SMA-50 < SMA-200 (death-cross regime)
* **Chop** — anything else (transitions, sideways)

This is purely a *viewing lens* — it is not used by FRACTAL itself and is
intentionally simple so it doesn't compete with FRACTAL's own regime
detection.

### Null baseline
The Robustness tab compares the strategy against a "random null" — synthetic
strategies with the same trade count, same duration distribution and same
long/short ratio, but with entry times chosen uniformly at random. If your
real strategy's Sharpe isn't far from the null distribution's, there is no
edge — what looks like skill is just exposure.

---

## Tabs

| Tab | Purpose |
|---|---|
| **Overview** | Headline KPIs, convergence verdict, equity curve, health-check strip |
| **Equity & Drawdown** | All-runs overlay, percentile bands, MTM vs closed drawdown |
| **Trade Metrics** | 7-group statistical grid, distributions, long-vs-short, trade table |
| **Trade Timeline** | Trade markers on the BTC price chart; aggregated heatmap for all-runs |
| **Distributions** | Trade-return shape, hold-time, Q-Q plot, per-run small multiples |
| **Regimes** | Per-regime breakdown of returns, win rate, frequency |
| **vs Buy & Hold** | Excess return, rolling Sharpe, per-run vs BH, alpha hypothesis test |
| **Robustness** | Null baseline, Lorenz concentration, alpha p-value |
| **Convergence** | Running median + IQR fan, SEM trajectories, per-metric verdicts |

---

## Architecture

```
backtest_result_visualiser/
├── core/                          framework-agnostic data layer (testable in isolation)
│   ├── loader.py                  discover & load trades + prices
│   ├── equity.py                  closed and mark-to-market equity matrices
│   ├── metrics.py                 per-run scalar metrics (Sharpe variants etc.)
│   ├── aggregates.py              cross-run percentiles, convergence scoring
│   ├── benchmark.py               buy & hold reconstruction
│   ├── regime.py                  SMA-based bull/chop/bear classification
│   ├── integrity.py               data integrity / health checks
│   ├── robustness.py              null baseline, Lorenz, hypothesis tests
│   └── store.py                   DataStore singleton — lazy cached_property
├── app/                           Dash application
│   ├── app.py                     instance + tab router + global state stores
│   ├── theme.py                   Plotly template (dark + amber)
│   ├── metric_info.py             plain-English descriptions for info-icon tooltips
│   ├── components/                kpi_tile, info_icon, header, formatting helpers
│   ├── tabs/                      one module per tab — each exports layout() + register_callbacks()
│   └── assets/                    CSS, fonts, logo
└── __main__.py                    python -m backtest_result_visualiser
```

The **DataStore** is built once at startup; every expensive computation is
behind a `cached_property` so subsequent reads are free. Tabs are stateless
views over the store; cross-tab state (highlighted runs, active tab, currently
shown distribution) lives in `dcc.Store` components in the layout.

---

## Deferred features

These were considered and consciously deferred. Listed here so they're not
forgotten when calibration moves to live readiness.

### Trade-reshuffling Monte Carlo
Take one run's realised trades, shuffle their *order* 1000 times, reconstruct
equity, and look at the distribution of max drawdowns. Tells you: *"given
trades of this quality, what's the worst DD I'd expect 95 % of the time?"* —
often substantially worse than the single observed DD. Complementary to the
existing across-runs MC.

### Cost-sensitivity slider
A control that adds *X* basis points per trade and re-computes every metric
in real time. Answers "at what fee level does this stop being viable?" — the
margin of safety against fee changes or slippage spikes in adverse conditions.

### Kelly-optimal sizing
Given the empirical win rate and avg win/loss, compute the Kelly fraction.
Even if you don't size at full Kelly, knowing it tells you whether you're
under- or over-sizing.

### Live-vs-backtest drift monitor
Once trading live, log live trades into the same schema and compare against
the MC distribution from the most recent calibration backtest. Flag when
realised Sharpe falls below the 5th percentile of the backtest distribution —
the "the model has stopped working" signal you want screaming at you before
losing serious money.

### Walk-forward / out-of-sample analysis
Train on first 12 months, test on last 12. Repeat with rolling windows.
Catches strategies that work in-sample but degrade out-of-sample (the most
common backtest failure mode).

### Tail-risk panel
VaR, CVaR (expected shortfall), max single-trade loss, probability of N %
drawdown over a future horizon.

### Trade attribution by time-of-day / day-of-week
Reveals concentration in specific market sessions. Useful for live deployment
(can you afford the infrastructure to trade those sessions?).

### Cache to disk
Pickle the loaded trades + prices keyed on file mtimes; drops cold-start from
~10 s to <1 s.

---

## Notes on iteration cadence

The visualiser is intentionally *not* a one-shot artefact. As FRACTAL evolves
(sizing model, regime detector, exchange targets), the methodological choices
in this README need to be revisited. When making a meaningful change to the
underlying simulation, do a paired diff: re-run the same MC seed before and
after, and confirm the dashboard's distributions move in the expected
direction.
