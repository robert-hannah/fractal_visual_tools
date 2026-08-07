# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local
from real_time_visualiser.window import Window

global pygame_window


def start_visual():
    """ Initialises pygame window and starts rendering loop """
    global pygame_window
    pygame_window = Window()

def stop_visual():
    """ Gracefully terminates pygame window """
    global pygame_window
    if pygame_window:
        pygame_window.stop()

def is_running() -> bool:
    """ True while the window is open. Goes False once the user closes it. """
    global pygame_window
    return bool(pygame_window) and pygame_window.is_running()

def update_data(
        candles: dict[str, list[dict[str, float | int]]],
        features: dict[str, dict[str, dict[str, list[float | int]]]],
        account_data: dict[str, float | int],
        trade_overview: dict[str, float | int],
        trade_log: list[dict[str, float | int | str]]
):
    """ Update data in the pygame window """
    global pygame_window
    if pygame_window:
        pygame_window.update_queue(
            candles, features, account_data, trade_overview, trade_log
        )
