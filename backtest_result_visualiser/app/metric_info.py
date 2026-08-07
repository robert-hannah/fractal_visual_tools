# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser — plain-English metric descriptions
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Per-metric tooltip text. Markdown is supported.
METRIC_INFO: dict[str, str] = {
    # ----- headline / risk-adjusted --------------------------------------
    "sharpe": (
        "**Sharpe ratio.** Average daily return divided by the *total* "
        "volatility of returns, annualised.\n\n"
        "Rule of thumb: **>1** is decent, **>2** is excellent, **>3** is rare. "
        "Penalises *all* volatility — calm upward grinds look better than wild ones."
    ),
    "per_trade_sharpe": (
        "**Per-trade Sharpe.** Computed from the *per-trade* return series, "
        "annualised by trade cadence. More representative than daily Sharpe "
        "for high-frequency strategies. *Often overstated* if trades are "
        "autocorrelated — compare with Newey-West Sharpe."
    ),
    "nw_sharpe": (
        "**Newey-West adjusted Sharpe.** Per-trade Sharpe with serial-correlation "
        "adjustment (Bartlett kernel, lag = N^⅓). If positive autocorrelation exists "
        "(winning streaks), the unadjusted Sharpe overstates the edge — this number "
        "is the more honest one. **Trust this when in doubt.**"
    ),
    "sortino": (
        "**Sortino ratio.** Same as Sharpe but only the *downside* volatility "
        "is in the denominator — upside swings don't count against you.\n\n"
        "Usually higher than Sharpe for the same strategy. Useful when the "
        "return distribution is skewed."
    ),
    "calmar": (
        "**Calmar ratio.** Total return divided by max drawdown.\n\n"
        "Tells you how much pain you had to swallow for each unit of return. "
        "**>1** is solid."
    ),
    "recovery_factor": (
        "**Recovery factor.** Total return divided by max drawdown.\n\n"
        "Similar to Calmar; how easily the strategy recovers from its "
        "worst hit. Higher = better."
    ),
    "ulcer_index": (
        "**Ulcer Index.** Root-mean-square of drawdown over the whole period.\n\n"
        "Captures both *how deep* and *how long* the drawdowns are. "
        "Lower = better. A flat equity curve has Ulcer ≈ 0."
    ),
    # ----- returns -------------------------------------------------------
    "total_return_pct": (
        "**Total return %**. Final balance compared to the starting $10,000. "
        "Doesn't account for risk — pair it with Sharpe or Max DD to know "
        "if it was earned cleanly."
    ),
    "final_balance": "Final account balance at the end of the backtest, starting from $10,000.",
    "max_drawdown_pct": (
        "**Maximum drawdown.** The worst peak-to-trough fall the strategy "
        "ever experienced, as a percentage.\n\n"
        "Less negative is better. **−10%** is mild, **−25%** is rough, "
        "**−50%+** would have most live traders pulling the plug."
    ),
    # ----- outcomes ------------------------------------------------------
    "win_rate": (
        "**Win rate.** Percentage of trades that closed profitable.\n\n"
        "Higher *isn't always better*: a 30%-win-rate trend follower with "
        "huge winners can beat a 70%-win-rate scalper with tiny wins and "
        "occasional big losses. Pair with **profit factor** and **expectancy**."
    ),
    "loss_rate": "Percentage of trades that closed in loss. The complement of win rate.",
    "profit_factor": (
        "**Profit factor** = gross profits ÷ gross losses.\n\n"
        "**1.0** = break even. **>1.5** is good. **>2.0** is excellent. "
        "If wins and losses are symmetric, profit factor close to 1 means "
        "you're slightly better than coin-flipping."
    ),
    "expectancy": (
        "**Expectancy ($)**. The average $ a single trade is expected to make.\n\n"
        "Computed as: win_rate × avg_win + loss_rate × avg_loss. "
        "Positive = profitable per trade on average."
    ),
    # ----- counts --------------------------------------------------------
    "total_trades": "Total number of closed positions in the run.",
    "long_trades": "Number of long (buy-then-sell) trades.",
    "short_trades": "Number of short (sell-then-buy) trades.",
    "long_short_ratio": (
        "**Long/short ratio.** Longs divided by shorts.\n\n"
        "**>1** = long-biased. A strongly directional ratio in a sideways "
        "market is worth investigating: is the algo blind to a regime?"
    ),
    # ----- $ returns -----------------------------------------------------
    "avg_win_value": "Average $ profit of a winning trade.",
    "avg_loss_value": "Average $ loss of a losing trade (negative number).",
    "best_trade_value": "Best single-trade profit in $.",
    "worst_trade_value": "Worst single-trade loss in $ (negative number).",
    # ----- % returns -----------------------------------------------------
    "avg_win_pct": "Average percentage gain of winning trades.",
    "avg_loss_pct": "Average percentage loss of losing trades.",
    "best_trade_pct": "Best single-trade percentage gain.",
    "worst_trade_pct": "Worst single-trade percentage loss.",
    # ----- duration ------------------------------------------------------
    "avg_hold_minutes": (
        "**Average holding time.** Mean time a position stays open. "
        "Combined with median it tells you whether a few extreme holders "
        "are skewing the picture."
    ),
    "median_hold_minutes": "Median holding time — robust to outliers, often more representative than the mean.",
    "longest_hold_minutes": "Longest single position duration in the run.",
    "shortest_hold_minutes": "Shortest single position duration in the run.",
    # ----- cadence -------------------------------------------------------
    "avg_gap_minutes": "Average time between consecutive trade *closes*. Captures how often the algo finishes positions.",
    "longest_gap_minutes": "Longest stretch with no trades closing — the strategy's longest 'quiet' period.",
    "trades_per_day": "Average number of closed trades per 24h. Indicates strategy frequency (HFT vs swing).",
    "time_in_market_pct": (
        "**Time in market.** Sum of position durations divided by the "
        "backtest span. Can exceed 100% if multiple positions are held "
        "concurrently. Tells you how much of the time capital is at risk."
    ),
    # ----- streaks -------------------------------------------------------
    "max_consecutive_wins": "Longest run of consecutive winning trades.",
    "max_consecutive_losses": (
        "Longest run of consecutive losing trades. Worth checking the "
        "psychological size of this — would you keep trading the system through it?"
    ),
    # ----- long/short breakdown -----------------------------------------
    "long_win_rate": "Win rate when going long. Asymmetry vs short win rate hints at directional bias.",
    "short_win_rate": "Win rate when shorting.",
    "long_avg_return_value": "Mean $ P&L of long trades.",
    "short_avg_return_value": "Mean $ P&L of short trades.",
}


# Panel- and chart-level tooltips
PANEL_INFO: dict[str, str] = {
    "overview_equity": (
        "**Equity curve.** Account balance over time. In 'all-runs' mode, "
        "the orange line is the **median** across runs and the shaded fans "
        "are the **25–75th** (darker) and **5–95th** (lighter) percentiles "
        "across all 100 Monte Carlo runs. The dashed teal line is a "
        "**$10k buy-and-hold** of BTC for the same window."
    ),
    "overview_verdict": (
        "**Verdict panel.** Quick read: the donut shows median win rate "
        "across runs. **Profit factor** above the dashes; **Sharpe σ** "
        "(standard deviation of Sharpe across runs) on the right — low σ "
        "means the runs all converged on a similar quality."
    ),
    "overview_convergence": (
        "**Convergence score.** How confident we are that another N runs "
        "wouldn't move the headline numbers much. Each metric earns a score "
        "based on its **standard error / mean** at N=100 runs.\n\n"
        "**SEM/mean < 0.5%** = 100%. **> 5%** = 0%. Overall = average across "
        "Sharpe, Sortino, Win rate, Return, Max DD."
    ),
    "equity_drawdown": (
        "**Drawdown** = current balance minus running peak, as a percentage. "
        "Always ≤ 0. The deepest valley is the max drawdown. The width of "
        "a valley shows recovery time."
    ),
    "metrics_long_short": (
        "Per-direction comparison. Big asymmetry — say longs win 60% and "
        "shorts win 40% — suggests the algo has directional bias or that "
        "the test window favoured one side."
    ),
    "metrics_asymmetry": (
        "**Win/loss size asymmetry.** Overlay of winning vs losing trade $ "
        "amounts. A profitable strategy with low win rate must show wins "
        "extending further into positive territory than losses extend into "
        "negative."
    ),
    "timeline_chart": (
        "**Where trades happened.** Markers show the close of each trade "
        "on the BTC price chart. Single-run view shows individual markers "
        "(sampled if there are >5000). All-runs view aggregates trade "
        "density across runs as a heatmap."
    ),
    "distributions_returns": (
        "**Distribution of trade returns.** Bell-shape is unusual in finance — "
        "expect *fat tails*. Mean (orange) vs median (white): if the mean is "
        "noticeably higher than the median, big wins are pulling the average up."
    ),
    "distributions_duration": (
        "**Hold durations** on a log scale (heavy-tailed in practice). "
        "Median is the middle. A long right tail = a few rarely-closed positions."
    ),
    "distributions_qq": (
        "**Q-Q plot vs Normal.** If points sit on the dashed line, trade "
        "returns are normally distributed. **Deviation at the tails** "
        "(points peeling off the line at the ends) means **fat tails** — "
        "extreme outcomes happen more often than a Normal would predict."
    ),
    "distributions_multiples": (
        "**Small multiples.** For each headline metric, the distribution "
        "across the 100 Monte Carlo runs. **Narrow** = the metric is stable "
        "across runs (you can trust the median). **Wide** = the metric is "
        "noisy run-to-run; one backtest could be misleading."
    ),
    "benchmark_excess": (
        "**Excess return curve.** Strategy total-return minus buy-and-hold "
        "total-return, in percentage points. Grinding upward = real alpha. "
        "Crashing down = strategy is destroying value vs just holding BTC."
    ),
    "benchmark_rolling_sharpe": (
        "**Rolling 30-day Sharpe.** Annualised Sharpe of the trailing month, "
        "for the strategy vs buy-and-hold. If the strategy line consistently "
        "sits above the BH line, the algo has a real edge through the cycle."
    ),
    "benchmark_per_run": (
        "**Per-run final return.** Each bar is one Monte Carlo run, sorted. "
        "Green = beat buy-and-hold; red = lost to buy-and-hold. The dashed "
        "line is the BH return."
    ),
    "convergence_grid": (
        "**Running median + IQR fan** for each headline metric, against N runs "
        "included. As N grows the orange line should settle, the IQR fan "
        "should narrow. If they're still wandering at N=100, you need more runs."
    ),
    "convergence_sem": (
        "**SEM normalised by |mean|** on a log scale. This is how tightly the "
        "**mean** is pinned down. Below 1% (dashed line) is a reasonable "
        "stability target. Below 0.1% is excellent."
    ),
    # ----- header --------------------------------------------------------
    "info_ratio": (
        "**Information ratio.** Like Sharpe but for excess returns over "
        "the benchmark. Measures the consistency of alpha. **>0.5** is "
        "considered respectable for an active strategy."
    ),
    "beta": (
        "**Beta to BTC.** How much the strategy moves when BTC moves.\n\n"
        "**β=1** moves 1-for-1 with BTC. **β=0** is uncorrelated. "
        "**β<0** is anti-correlated (rare and valuable). A market-neutral "
        "strategy targets β ≈ 0."
    ),
    "edge_vs_hodl": (
        "**Edge vs HODL.** Strategy return minus buy-and-hold return for "
        "the same window. **Positive** means the active strategy added value "
        "over just holding BTC."
    ),
    "runs_beating_hodl": (
        "**Runs beating HODL.** What % of the 100 Monte Carlo runs ended "
        "with a higher return than buy-and-hold. Closer to 100% means the "
        "edge is robust, not luck."
    ),
}
