# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local
from real_time_visualiser.window import Window
from real_time_visualiser.internal_types.candle import Candle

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

def update_data(
        candles: dict[str, list[dict[str, float | int]]],
        # feature_key: dict[str, dict[str, dict[str, float | int]]],
        # account_data: dict[str, float | int],
        # trade_log : list[dict[str, float | int]]
):
    """ Update data in the pygame window """
    global pygame_window
    if pygame_window:
        pygame_window.update_queue(candles)
