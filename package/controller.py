# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FRACTAL LiveVisuals: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local
from package.pygame.window import Window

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

def update_data(new_candles, new_trades):
    """ Update data in the pygame window """
    global pygame_window
    if pygame_window:
        # TODO: This...
        pygame_window.update_data(new_candles, new_trades)
