# FRACTAL · Real-Time Visualiser

Desktop live viewer for a running FRACTAL strategy. A pygame window showing
candles across six timescales, indicator overlays, open/closed trade markers,
a margin-aware account panel and a scrolling trade log.

Where the [Backtest Result Visualiser](../backtest_result_visualiser/README.md)
answers *"was this strategy any good?"* after the fact, this answers *"what is
it doing right now?"* while it runs.

---

## Running the demo

```bash
source venv/bin/activate
python -m real_time_visualiser.test_run
```

`test_run.py` drives the window with synthetic candles, indicators, account
state and trades — no FRACTAL instance required. It is the fastest way to see
what the viewer looks like, and doubles as a worked example of the data
contract below.

### Controls

| Key | Action |
|---|---|
| ↑ / ↓ | Grow / shrink the window (16:10 is preserved, 800–2150 px wide) |
| ← / → | Zoom the candle display out / in |
| Click | Timescale buttons and indicator toggles in the feature key |

The window centres on your primary display. To park it elsewhere, set
`SDL_VIDEO_WINDOW_POS="<x>,<y>"` in the environment before starting.

---

## Public API

The whole module is three functions:

```python
from real_time_visualiser import start_visual, stop_visual, update_data, is_running

start_visual()                  # opens the window, starts the render thread
update_data(                    # push a frame of state; call as often as you like
    candles,                    # dict[timescale_name, list[candle dict]]
    features,                   # dict[timescale_name, dict[feature_name, dict[series_name, list[float]]]]
    account_data,               # dict[str, float]
    trade_overview,             # dict[str, float | int]
    trade_log,                  # list[trade dict]
)
is_running()                    # False once the user closes the window
stop_visual()                   # closes the window
```

`start_visual()` spawns a **daemon render thread**, so it returns immediately
and never blocks your trading loop. `update_data()` puts a snapshot on a queue
which the render loop drains at its own pace (30 fps) — pushing faster than
that is harmless, the viewer simply renders the most recent snapshot it has.

Poll `is_running()` in your update loop so closing the window ends the run
cleanly rather than leaving your process pushing frames at a dead viewer:

```python
start_visual()
try:
    while is_running():
        update_data(...)
        time.sleep(5)
finally:
    stop_visual()
```

---

## Data contract

Every timescale key is the `.name` of a `Timescale` enum member: `M1`, `M5`,
`M15`, `M30`, `H1`, `H4`. **All six must be present** in `candles` and
`features` — `Data.populate_from_fractal()` indexes them directly.

### `candles`

```python
{"M1": [{"timestamp_ms": int, "open": float, "high": float,
         "low": float, "close": float, "volume": float}, ...], ...}
```

### `features`

Indicator series, keyed by instance name then by output series. An indicator
with several outputs (MACD) exposes one key per line:

```python
{"M1": {
    "EMA_50":         {"EMA": [...]},
    "RSI_24":         {"RSI": [...]},
    "MACD_24_12_24":  {"MACD": [...], "SIGNAL": [...], "HISTOGRAM": [...]},
}, ...}
```

Supported overlays live in `widgets/candle_display/elements/candle_features/`:
`ema.py`, `sma.py`, `rsi.py`, `macd.py`. EMA and SMA draw directly over the
candles; RSI and MACD each get their own sub-panel below them, stacked in the
order they were toggled on.

Feature names are dispatched by **substring match** — a name containing `MACD`
renders as a MACD, one containing `RSI` as an RSI. The instance suffix is free
text, so `EMA_50` and `EMA_200` are both EMAs and appear separately in the
feature key.

### `account_data`

Margin-aware account state. `margin_level` — equity ÷ used margin — is the key
risk number the panel highlights.

```
total_account_value, account_value_available, capital_deployed,
current_leverage, full_notional_exposure, equity, margin_rate,
unrealised_pnl, used_margin, margin_level, margin_call_level
```

#### Reading the margin panel

Three numbers sit on the margin row beneath the rings, coloured by danger
state. They tell one story together:

* **Margin Level** — the headline safety ratio, shown as a multiple (e.g.
  `32.97×`). Computed as `equity / used_margin`: *how many times over can my
  equity cover the margin the broker has locked?* Higher is safer. The ring
  fills as `margin_call_level / margin_level`, so it empties toward safety and
  fills toward the call.
* **Used Margin** — cash the broker has ring-fenced as collateral. Not a loss,
  just locked. `full_notional_exposure × margin_rate`: at 4.5× leverage on
  £4,122 deployed with a 2 % margin rate, £371 is locked and the rest of your
  equity is free. Closing all trades returns it to zero.
* **Call at £X** — the equity level that triggers a margin call,
  `used_margin × margin_call_level`. With `margin_call_level = 1.0` that is
  simply used margin: the call fires the moment equity falls to what the broker
  has locked. This is the most actionable of the three — a concrete floor your
  equity must not touch.

### `trade_overview`

```
value_in_active_trades, active_trade_count, value_in_pending_trades,
pending_trade_count, long_trades_active_or_pending_count,
short_trades_active_or_pending_count, all_trades_active_or_pending_count,
total_runtime_realised_pnl, best_trade_pnl, worst_trade_pnl,
win_rate, closed_trade_count
```

### `trade_log`

One dict per trade. Trades with `trade_state: "OPEN"` are drawn on the candle
chart as entry markers with stop-loss and take-profit levels; closed trades
render as entry→exit segments.

```
uid, is_valid, ticker, trade_direction ("LONG" | "SHORT"),
trade_size_value, trade_size_with_leverage_value,
time_of_candle_ms, time_of_signal_ms, time_of_validation_ms,
time_of_execution_ms, time_of_close_ms,
target_entry_price, actual_entry_price, actual_exit_price,
stop_loss_value, stop_loss_percentage,
take_profit_value, take_profit_percentage,
risk_reward_ratio, signal_agent_name, trade_state, trade_result_value
```

See `test_run.py` for a complete, populated example of all five payloads.

---

## Architecture

```
real_time_visualiser/
├── visualiser.py          public API: start_visual / stop_visual / update_data
├── window.py              pygame window, render thread, event loop, layout
├── internal_types/
│   ├── data.py            Data — the render loop's view of the world
│   ├── candle.py          Candle
│   ├── trade.py           Trade
│   ├── trade_log.py       TradeLog
│   ├── trade_overview.py  TradeOverview
│   ├── account_data.py    AccountData
│   └── timescale.py       Timescale enum (M1 … H4)
├── widgets/
│   ├── widget.py          Widget base — percentage-based layout + on_click
│   ├── header/            title bar
│   ├── account_overview/  account + margin panel
│   ├── timescale_selector/ M1…H4 buttons
│   ├── feature_key/       indicator toggles
│   ├── trade_log/         scrolling trade table
│   └── candle_display/
│       ├── price_to_pixel_calc.py   price ↔ pixel mapping
│       └── elements/                candles, grid, cursor, axis labels,
│                                    price line, trade overlay, text overlay,
│                                    candle_features/ (EMA, SMA, RSI, MACD)
└── utilities/             colours, fonts, anti-aliased line drawing
```

**Widgets are rebuilt every frame** and positioned in percentages of the
current window size — `Widget(width, height, x%, y%, w%, h%)` — which is what
makes the layout survive resizing without any reflow logic. State that must
persist across frames (selected timescale, active indicators) lives on `Data`,
not on the widgets.

The render loop owns all pygame state and runs on its own thread; the only
crossing point is the `Queue` in `Window.update_queue()`. Don't touch widgets
or `Data` from your trading thread — push a snapshot through `update_data()`
instead.

---

## Status

This is **Iteration 1** and the older of the two tools. It is functional and
the demo runs, but it is rougher than the backtest dashboard: there are no
tests, the layout constants are tuned for a 16:10 window, and wiring it to a
live FRACTAL instance is left to the caller — nothing in this repository
connects to an exchange.
