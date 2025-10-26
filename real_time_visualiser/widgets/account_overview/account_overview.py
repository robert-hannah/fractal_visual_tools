# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package
import pygame

# Local
from real_time_visualiser.widgets.widget import Widget
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.utilities.colours import *


class AccountOverview(Widget):
    def __init__(
            self,
            parent_width: int,
            parent_height: int,
            x_start_perc: float,
            y_start_perc: float,
            width_perc: float,
            height_perc: float,
    ):
        super().__init__(
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc, bg_colour=WID_BG
        )

        self.font_s = pygame.font.SysFont("verdana", int(self._width / 30))
        self.font_s_bold = pygame.font.SysFont("verdana", int(self._width / 30), bold=True)
        self.font_m_bold = pygame.font.SysFont("verdana", int(self._width / 20), bold=True)
        self.font_m = pygame.font.SysFont("verdana", int(self._width / 20))
        self.font_l = pygame.font.SysFont("verdana", int(self._width / 7))

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = None
    ):
        # Update geometry
        self.update_with_parent(*parent_size, *parent_position)
        pygame.draw.rect(
            surface,
            self.bg_colour,
            (self._x, self._y, self._width, self._height),
            border_radius=self.border_radius
        )

        x, y = self.get_position()
        top_margin = self._width / 30
        left_margin = self._width / 26

        # Title
        ohlc_surface = self.font_m_bold.render("Account Overview", True, WHITE)
        surface.blit(ohlc_surface, (x + left_margin, y + top_margin))

        # Balance
        ohlc_surface = self.font_s.render("Realised Balance:", True, ACCENT)
        surface.blit(ohlc_surface, (x + left_margin * 1.5, y + top_margin * 3.5))
        ohlc_surface = self.font_l.render("£123,456.78", True, ACCENT)
        surface.blit(ohlc_surface, (x + left_margin * 1.5, y + top_margin * 5))

        # Active trade_log
        ohlc_surface = self.font_s.render("Amount in Trades:", True, ACCENT)
        surface.blit(ohlc_surface, (x + left_margin * 1.5, y + top_margin * 10.5))
        ohlc_surface = self.font_s.render("Active Trades:", True, ACCENT)
        surface.blit(ohlc_surface, (x + left_margin * 1.5, y + top_margin * 12.5))

        ohlc_surface = self.font_s_bold.render("1.23%", True, ACCENT)
        surface.blit(ohlc_surface, (x + left_margin * 9, y + top_margin * 10.5))
        ohlc_surface = self.font_s_bold.render("/   £123.45", True, ACCENT)
        surface.blit(ohlc_surface, (x + left_margin * 12.25, y + top_margin * 10.5))
        ohlc_surface = self.font_s_bold.render("2", True, ACCENT)
        surface.blit(ohlc_surface, (x + left_margin * 9, y + top_margin * 12.5))
