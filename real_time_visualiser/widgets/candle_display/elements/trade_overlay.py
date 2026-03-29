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
from real_time_visualiser.widgets.candle_display.price_to_pixel_calc import PriceToPixelCalc
from real_time_visualiser.utilities import *


class TradeOverlay(Widget):
    def __init__(
            self,
            parent_width: int,
            parent_height: int,
            x_start_perc: float,
            y_start_perc: float,
            width_perc: float,
            height_perc: float
    ):
        super().__init__(
            parent_width, parent_height, x_start_perc, y_start_perc, width_perc, height_perc
        )

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = None,
            price_to_pixel_calc: PriceToPixelCalc = None
    ):
        self.update_with_parent(*parent_size, *parent_position)

        if not data or not data.trade_log or not data.trade_log.trades:
            return

        candles = data.get_candles_for_selected_timescale()
        if not candles:
            return

        spacer = self._width / (32 * 6.06)
        font = get_font(self._height / 65)

        # Build a sorted list of (timestamp_ms, centre_x) so we can do a floor lookup.
        # candles[0] is the most recent candle and renders at the far right.
        total = len(candles)
        sorted_candle_xs: list[tuple[int, float]] = []
        for i, candle in enumerate(candles):
            reversed_pos = total - 1 - i
            cx = self._x + spacer + reversed_pos * spacer * 6 + 2.25 * spacer
            sorted_candle_xs.append((candle.timestamp_ms, cx))
        sorted_candle_xs.sort(key=lambda t: t[0])  # oldest → newest

        current_price_y = int(price_to_pixel_calc.find_pixel_from_price(candles[0].c))
        x_right = int(self._x + self._width)
        chart_top = int(self._y)
        chart_bottom = int(self._y + self._height)

        for trade in data.trade_log.trades:
            if trade.trade_state not in ("OPEN", "CLOSED"):
                continue

            entry_y = int(price_to_pixel_calc.find_pixel_from_price(trade.target_entry_price))
            sl_y = int(price_to_pixel_calc.find_pixel_from_price(trade.stop_loss_value))
            tp_y = int(price_to_pixel_calc.find_pixel_from_price(trade.take_profit_value))

            exec_x = self._floor_candle_x(sorted_candle_xs, trade.time_of_execution_ms)

            if trade.trade_state == "OPEN":
                if exec_x is None:
                    continue

                entry_x = int(exec_x)

                # Subtle SL/TP background band
                band_top = max(chart_top, min(sl_y, tp_y))
                band_bot = min(chart_bottom, max(sl_y, tp_y))
                if band_bot > band_top and x_right > entry_x:
                    band_surf = pygame.Surface((x_right - entry_x, band_bot - band_top), pygame.SRCALPHA)
                    band_surf.fill((255, 255, 255, 12))
                    surface.blit(band_surf, (entry_x, band_top))

                # Dashed horizontal lines spanning execution → right edge
                if chart_top <= sl_y <= chart_bottom:
                    self._dashed_hline(surface, RED, entry_x, x_right, sl_y)
                if chart_top <= tp_y <= chart_bottom:
                    self._dashed_hline(surface, GREEN, entry_x, x_right, tp_y)
                if chart_top <= entry_y <= chart_bottom:
                    self._dashed_hline(surface, YELLOW, entry_x, x_right, entry_y)

                # Diagonal line from entry price → current price at right edge
                if chart_top <= entry_y <= chart_bottom:
                    pygame.draw.line(
                        surface, (*YELLOW, 140),
                        (entry_x, entry_y),
                        (x_right, current_price_y),
                        1
                    )

                # Vertical spine at execution candle spanning SL → TP
                spine_top = max(chart_top, min(sl_y, tp_y))
                spine_bot = min(chart_bottom, max(sl_y, tp_y))
                if spine_bot > spine_top:
                    pygame.draw.line(surface, YELLOW, (entry_x, spine_top), (entry_x, spine_bot), 1)

                # Right-side price labels
                label_x = x_right + 4
                if chart_top <= sl_y <= chart_bottom:
                    self._draw_label(surface, font, f"SL {trade.stop_loss_value:,.2f}", label_x, sl_y, RED)
                if chart_top <= tp_y <= chart_bottom:
                    self._draw_label(surface, font, f"TP {trade.take_profit_value:,.2f}", label_x, tp_y, GREEN)

            elif trade.trade_state == "CLOSED":
                close_x = self._floor_candle_x(sorted_candle_xs, trade.time_of_close_ms)
                if exec_x is None or close_x is None:
                    continue

                entry_x = int(close_x)  # This is a bit dodge, not sure what's up here, but it looks correct when it's switched
                end_x = int(exec_x)     # This is all claude code, and it used up all it's tokens trying to correct this lol

                # Vertical spine at entry candle spanning SL → TP
                spine_top = max(chart_top, min(sl_y, tp_y))
                spine_bot = min(chart_bottom, max(sl_y, tp_y))
                if spine_bot > spine_top:
                    pygame.draw.line(surface, MED_GRAY, (entry_x, spine_top), (entry_x, spine_bot), 1)

                # Horizontal tick marks at entry, SL and TP on the entry candle
                tick = int(spacer * 5)
                if chart_top <= entry_y <= chart_bottom:
                    pygame.draw.line(surface, YELLOW, (entry_x - tick, entry_y), (entry_x + tick, entry_y), 1)
                if chart_top <= sl_y <= chart_bottom:
                    pygame.draw.line(surface, RED, (entry_x - tick, sl_y), (entry_x + tick, sl_y), 1)
                if chart_top <= tp_y <= chart_bottom:
                    pygame.draw.line(surface, GREEN, (entry_x - tick, tp_y), (entry_x + tick, tp_y), 1)

                # Dashed diagonal line from entry price to close price
                close_y = int(price_to_pixel_calc.find_pixel_from_price(trade.close_price))
                if chart_top <= entry_y <= chart_bottom and chart_top <= close_y <= chart_bottom:
                    self._dashed_diag_line(surface, WHITE, entry_x, entry_y, end_x, close_y)

                # 'x' marker at close price / close time
                if chart_top <= close_y <= chart_bottom:
                    self._draw_x(surface, WHITE, end_x, close_y, size=5)

                # Win / loss badge above the 'x' marker
                is_win = trade.trade_result_value > 0
                badge_colour = GREEN if is_win else RED
                result_char = "W" if is_win else "L"
                badge_text = f"{result_char} {trade.trade_result_percentage:+.1f}%"
                badge_surf = font.render(badge_text, True, DARK_BG)
                bw, bh = badge_surf.get_size()
                bx = end_x - bw // 2 - 3
                by = close_y - bh - 10
                if chart_top <= by:
                    pygame.draw.rect(surface, badge_colour, (bx, by, bw + 6, bh + 4), border_radius=3)
                    surface.blit(badge_surf, (bx + 3, by + 2))

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _floor_candle_x(
            sorted_candle_xs: list[tuple[int, float]],
            timestamp_ms: int
    ) -> float | None:
        """Return the x centre of the newest candle whose timestamp <= timestamp_ms.
        Returns None if timestamp_ms precedes all visible candles."""
        result = None
        for ts, cx in sorted_candle_xs:
            if ts <= timestamp_ms:
                result = cx
            else:
                break
        return result

    @staticmethod
    def _dashed_hline(
            surface: pygame.Surface,
            color: tuple,
            x_start: float,
            x_end: float,
            y: int,
            dash: int = 6,
            gap: int = 4
    ):
        x = x_start
        while x < x_end:
            pygame.draw.line(surface, color, (int(x), y), (int(min(x + dash, x_end)), y), 1)
            x += dash + gap

    @staticmethod
    def _dashed_diag_line(
            surface: pygame.Surface,
            color: tuple,
            x1: int,
            y1: int,
            x2: int,
            y2: int,
            dash: int = 6,
            gap: int = 4
    ):
        """Draw a dashed line between two arbitrary points."""
        dx = x2 - x1
        dy = y2 - y1
        length = (dx * dx + dy * dy) ** 0.5
        if length == 0:
            return
        steps = int(length / (dash + gap))
        for i in range(steps + 1):
            t_start = i * (dash + gap) / length
            t_end = min(t_start + dash / length, 1.0)
            sx = int(x1 + dx * t_start)
            sy = int(y1 + dy * t_start)
            ex = int(x1 + dx * t_end)
            ey = int(y1 + dy * t_end)
            pygame.draw.line(surface, color, (sx, sy), (ex, ey), 1)

    @staticmethod
    def _draw_x(
            surface: pygame.Surface,
            color: tuple,
            cx: int,
            cy: int,
            size: int = 5
    ):
        """Draw a small × centred at (cx, cy)."""
        pygame.draw.line(surface, color, (cx - size, cy - size), (cx + size, cy + size), 2)
        pygame.draw.line(surface, color, (cx + size, cy - size), (cx - size, cy + size), 2)

    @staticmethod
    def _draw_label(
            surface: pygame.Surface,
            font: pygame.font.Font,
            text: str,
            x: int,
            y: int,
            colour: tuple
    ):
        rendered = font.render(text, True, colour)
        rw, rh = rendered.get_size()
        bg = pygame.Surface((rw + 4, rh + 2), pygame.SRCALPHA)
        bg.fill((14, 14, 14, 180))
        surface.blit(bg, (x, y - rh // 2 - 1))
        surface.blit(rendered, (x + 2, y - rh // 2))
