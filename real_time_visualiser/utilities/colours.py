# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local

# LEGACY
DARK_BG = (14, 14, 14, 1)
DARK_GRAY = (30, 30, 30, 1)
MED_GRAY = (150, 150, 150, 1)
LIGHT_GRAY = (200, 200, 200, 1)

# FROM SCREENSHOT
WID_BG = (20, 22, 32, 1)
MED_BLUE = (45, 50, 73, 1)
LIGHT_BLUE = (64, 71, 102, 1)
GREEN = (77, 177, 136, 1)
RED = (202, 60, 81, 1)
BLUE = (91, 199, 231, 1)
YELLOW = (235, 177, 83, 1)
PURPLE = (106, 56, 112, 1)
ACCENT = (160, 164, 181, 1)

# RANDOS
PINK = (255, 105, 180, 1)
GOLD = (255, 215, 0, 1)
CYAN = (0, 255, 255, 1)
WHITE = (240, 240, 240, 1)
BLACK = (0, 0, 0, 1)


class IndicatorColourController:
    INDICATOR_INDEX = 0
    __INDICATOR_COLOURS = [
        GOLD,
        PINK,
        CYAN,
        PURPLE,
        GREEN,
        RED,
        BLUE,
        LIGHT_GRAY,
    ]

    @staticmethod
    def reset_index():
        IndicatorColourController.INDICATOR_INDEX = 0

    @staticmethod
    def get_indicator_colour():
        IndicatorColourController.INDICATOR_INDEX += 1
        return IndicatorColourController.__INDICATOR_COLOURS[IndicatorColourController.INDICATOR_INDEX - 1]
