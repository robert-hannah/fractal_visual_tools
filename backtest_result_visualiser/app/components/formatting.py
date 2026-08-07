# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Backtest Result Visualiser
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import numpy as np


def fmt_pct(value: float, decimals: int = 2, sign: bool = False) -> str:
    if value is None or np.isnan(value) or np.isinf(value):
        return "—"
    return f"{value:+.{decimals}f}%" if sign else f"{value:.{decimals}f}%"


def fmt_money(value: float, decimals: int = 2, sign: bool = False) -> str:
    if value is None or np.isnan(value) or np.isinf(value):
        return "—"
    prefix = "+" if sign and value >= 0 else ("-" if sign and value < 0 else "")
    return f"{prefix}${abs(value):,.{decimals}f}" if sign else f"${value:,.{decimals}f}"


def fmt_number(value: float, decimals: int = 2) -> str:
    if value is None or np.isnan(value) or np.isinf(value):
        return "—" if not np.isinf(value) else ("∞" if value > 0 else "-∞")
    return f"{value:,.{decimals}f}"


def fmt_int(value: float) -> str:
    if value is None or np.isnan(value) or np.isinf(value):
        return "—"
    return f"{int(value):,}"


def fmt_duration_minutes(minutes: float) -> str:
    """Human-readable: 4m, 2h 17m, 3d 4h."""
    if minutes is None or np.isnan(minutes) or np.isinf(minutes):
        return "—"
    minutes = float(minutes)
    if minutes < 60:
        return f"{minutes:.0f}m"
    if minutes < 60 * 24:
        h = int(minutes // 60)
        m = int(round(minutes - h * 60))
        return f"{h}h {m:02d}m"
    d = int(minutes // (60 * 24))
    h = int((minutes - d * 60 * 24) // 60)
    return f"{d}d {h}h"


def tone_for_value(value: float, good_high: bool = True) -> str:
    if value is None or np.isnan(value):
        return "default"
    if good_high:
        return "positive" if value > 0 else ("negative" if value < 0 else "default")
    return "negative" if value > 0 else ("positive" if value < 0 else "default")
