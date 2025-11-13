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
DARK_BG = (14, 14, 14)
DARK_GRAY = (30, 30, 30)
MED_GRAY = (150, 150, 150)
LIGHT_GRAY = (200, 200, 200)

# FROM SCREENSHOT
WID_BG = (20, 22, 32)
MED_BLUE = (45, 50, 73)
LIGHT_BLUE = (64, 71, 102)
GREEN = (77, 177, 136)
RED = (202, 60, 81)
BLUE = (91, 199, 231)
YELLOW = (235, 177, 83)
PURPLE = (106, 56, 112)
ACCENT = (160, 164, 181)

# RANDOS
PINK = (255, 105, 180)
GOLD = (255, 215, 0)
CYAN = (0, 255, 255)
WHITE = (240, 240, 240)
BLACK = (0, 0, 0)


class IndicatorColourController:
    INDICATOR_INDEX = 0
    __COLOURS = [
        GOLD,
        PINK,
        CYAN,
        PURPLE,
        GREEN,
        RED,
        BLUE,
        LIGHT_GRAY,
    ]

    __INDICATOR_COLOUR_DICT: dict[str, tuple[int, int, int, int]] = {}

    @staticmethod
    def __reset_index():
        IndicatorColourController.INDICATOR_INDEX = 0

    @staticmethod
    def __get_indicator_colour():
        IndicatorColourController.INDICATOR_INDEX += 1
        return IndicatorColourController.__COLOURS[IndicatorColourController.INDICATOR_INDEX - 1]

    @staticmethod
    def get_indicator_colour_dict(indicators: list[str]):
        previous_indicators = list(IndicatorColourController.__INDICATOR_COLOUR_DICT.keys())
        new_assignment_required = False

        if len(indicators) != len(previous_indicators) or previous_indicators != indicators:
            new_assignment_required = True

        if new_assignment_required:
            IndicatorColourController.__reset_index()
            IndicatorColourController.__INDICATOR_COLOUR_DICT = {}
            for indicator in indicators:
                if "MACD" in indicator:
                    IndicatorColourController.__INDICATOR_COLOUR_DICT[indicator] = GOLD
                elif "RSI" in indicator:
                    IndicatorColourController.__INDICATOR_COLOUR_DICT[indicator] = BLUE
                else:
                    IndicatorColourController.__INDICATOR_COLOUR_DICT[indicator] = IndicatorColourController.__get_indicator_colour()

        return IndicatorColourController.__INDICATOR_COLOUR_DICT

    @staticmethod
    def get_indicator_colour(indicator: str):
        return IndicatorColourController.__INDICATOR_COLOUR_DICT.get(indicator, (255, 255, 255))
