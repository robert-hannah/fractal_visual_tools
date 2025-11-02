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

def draw_thick_aaline_above(
        surface: pygame.Surface,
        colour: tuple[int],
        points: list[tuple[int, int]],
        thickness=3
):
    """
    Draws a visually thicker anti-aliased line by layering additional AA lines *above* the main one.
    """
    if thickness <= 1:
        pygame.draw.aalines(surface, colour, False, points)
        return

    # Draw main line first
    pygame.draw.aalines(surface, colour, False, points)

    # Draw additional lines slightly above (negative y offset)
    for off in range(1, thickness):
        offset_points = [(x, y - off) for (x, y) in points]
        pygame.draw.aalines(surface, colour, False, offset_points)
