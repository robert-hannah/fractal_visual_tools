# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Agent Training Area: environment_1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import pygame

# Local

VERDANA_REG = pygame.font.match_font("verdana", bold=False)
VERDANA_BOLD = pygame.font.match_font("verdana", bold=True)
VERDANA_ITALIC = pygame.font.match_font("verdana", italic=True)
VERDANA_BOLD_ITALIC = pygame.font.match_font("verdana", bold=True, italic=True)

_font_cache = {}

def get_font(size, bold=False, italic=False):
    key = (size, bold, italic)

    if key not in _font_cache:
        if bold and italic:
            path = VERDANA_BOLD_ITALIC
        elif bold:
            path = VERDANA_BOLD
        elif italic:
            path = VERDANA_ITALIC
        else:
            path = VERDANA_REG

        _font_cache[key] = pygame.font.Font(path, int(size))

    return _font_cache[key]
