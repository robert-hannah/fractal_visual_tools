# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from datetime import datetime

# Package
import pygame

# Local
from real_time_visualiser.widgets.widget import Widget
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.utilities import *

MAX_ROWS    = 6
ROW_COLS    = ["Time", "UID", "Agent", "Ticker", "Direction", "R/R", "Amount", "Entry", "S/L", "T/P", "Status", "P/L %", "P/L £"]
COL_WEIGHTS = [0.7,     1,   0.8,    0.8,       0.8,         0.9,     0.8,      0.8,     0.8,   1.3,   0.9,      0.7,     0.7]
# COL_WEIGHTS = [1 for i in range(len(ROW_COLS))]

ABANDONED_BG  = (80, 60, 40)
ABANDONED_COL = (200, 140, 80)


def _fmt_time(ms: int) -> str:
    try:
        return datetime.fromtimestamp(ms / 1000).strftime("%H:%M:%S")
    except Exception:
        return "—"


def _fmt_money(val: float, signed: bool = False, use_dollar = False) -> str:
    if val == 0:
        return "—"
    curr = "$" if use_dollar else "£"
    sign = "+" if signed and val > 0 else ""
    prefix = f"-{curr}" if val < 0 else f"{sign}{curr}"
    return f"{prefix}{abs(val):,.2f}"


def _fmt_price(val: float, use_dollar = False) -> str:
    curr = "$" if use_dollar else "£"
    return f"{curr}{val:,.2f}"


def _fmt_pct(val: float, signed: bool = False) -> str:
    if val == 0:
        return "—"
    sign = "+" if signed and val > 0 else ""
    return f"{sign}{val:.2f}%" if val >= 0 else f"{val:.2f}%"


class TradeLog(Widget):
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
        self._rebuild_fonts()

    def _rebuild_fonts(self):
        H = self._height
        self.font_title  = get_font(H / 8,  bold=True)
        self.font_header = get_font(H / 10, bold=True)
        self.font_row    = get_font(H / 11)
        self.font_row_b  = get_font(H / 11, bold=True)
        self.font_tag    = get_font(H / 12, bold=True)

    # ------------------------------------------------------------------
    #  Helpers
    # ------------------------------------------------------------------

    def _col_xs(self, x: float, pad_x: float) -> list[float]:
        usable  = self._width - pad_x * 2
        total_w = sum(COL_WEIGHTS)
        xs, cursor = [], x + pad_x
        for w in COL_WEIGHTS:
            xs.append(cursor)
            cursor += usable * (w / total_w)
        return xs

    def _tag(
            self,
            surface: pygame.Surface,
            text: str,
            bg: tuple,
            lx: float,
            cy: float,
            fixed_w: int,
            pad_y: int = 2,
            radius: int = 3,
    ):
        rendered = self.font_tag.render(text, True, WHITE)
        rw, rh   = rendered.get_size()
        pygame.draw.rect(surface, bg,
                         pygame.Rect(int(lx), int(cy - rh / 2 - pad_y), fixed_w, rh + pad_y * 2),
                         border_radius=radius)
        surface.blit(rendered, (int(lx + (fixed_w - rw) / 2), int(cy - rh / 2)))

    def _blit_col(self, surface, font, text, colour, lx, cy):
        rendered = font.render(text, True, colour)
        surface.blit(rendered, (int(lx), int(cy - rendered.get_height() / 2)))

    # ------------------------------------------------------------------
    #  Draw
    # ------------------------------------------------------------------

    def draw(
            self,
            surface: pygame.Surface,
            parent_size: tuple[int, int],
            parent_position: tuple[int, int] = (0, 0),
            data: Data = Data(),
            **kwargs
    ):
        self.update_with_parent(*parent_size, *parent_position)
        W, H = self._width, self._height

        pygame.draw.rect(surface, self.bg_colour,
                         (self._x, self._y, W, H), border_radius=self.border_radius)

        x, y  = self.get_position()
        pad_x = W / 80
        pad_y = H / 10

        TRACK_COL = (40, 44, 52)
        DIM       = (100, 110, 125)
        LONG_COL  = (72, 199, 142)
        SHORT_COL = (255, 100, 100)
        LONG_BG   = (40, 80, 60)
        SHORT_BG  = (80, 40, 40)
        OPEN_COL  = (140, 180, 220)
        OPEN_BG   = (30, 55, 80)
        PEND_COL  = (200, 160, 60)
        PEND_BG   = (70, 55, 25)
        ROW_ALT   = (35, 38, 46)

        dir_pill_w    = int(self.font_tag.size("SHORT")[0]     + 16)
        status_pill_w = int(self.font_tag.size("ABANDONED")[0] + 16)

        # ── Headers ───────────────────────────────────────────────────
        header_y = y + pad_y
        col_xs   = self._col_xs(x, pad_x)

        for i, label in enumerate(ROW_COLS):
            self._blit_col(surface, self.font_header, label, DIM, col_xs[i], header_y)

        line_y = header_y + self.font_header.size("A")[1] * 0.75
        pygame.draw.line(surface, TRACK_COL,
                         (int(x + pad_x), int(line_y)),
                         (int(x + W - pad_x), int(line_y)), 1)

        # ── Rows ──────────────────────────────────────────────────────
        if not data.trade_log:
            return

        row_h     = (H - pad_y * 1.4) / (MAX_ROWS + 1)
        row_start = header_y + row_h * 0.6

        # Sort through all trades, find MAX_ROWS most recent and order them by age (newest first)
        trades = sorted(data.trade_log.trades, key=lambda t: t.time_of_signal_ms, reverse=True)[:MAX_ROWS]

        for j, trade in enumerate(trades):

            row_cy  = row_start + row_h * (j + 1)
            row_top = row_cy - row_h * 0.48
            row_bot = row_cy + row_h * 0.48

            if j % 2 == 0:
                pygame.draw.rect(surface, ROW_ALT,
                                 pygame.Rect(int(x + pad_x * 0.4), int(row_top),
                                             int(W - pad_x * 0.8), int(row_bot - row_top)),
                                 border_radius=4)

            # ── Derive display values ──────────────────────────────────
            state     = str(trade.trade_state).upper()
            direction = str(trade.trade_direction).upper()
            pl_val    = float(trade.trade_result_value)
            pl_pct    = float(trade.trade_result_percentage)

            time_str  = _fmt_time(int(trade.time_of_signal_ms))
            entry_str = _fmt_price(float(trade.target_entry_price), use_dollar=True)
            sl_str    = _fmt_price(float(trade.stop_loss_value), use_dollar=True)
            tp_str    = _fmt_price(float(trade.take_profit_value), use_dollar=True)
            size_str  = _fmt_money(float(trade.trade_size_value))
            pl_val_str = _fmt_money(pl_val, signed=True)
            pl_pct_str = _fmt_pct(pl_pct,   signed=True)
            rr_str    = f"{float(trade.risk_reward_ratio):.2f}"

            # ── Colours ───────────────────────────────────────────────
            dir_bg = LONG_BG if direction == "LONG" else SHORT_BG

            if state == "OPEN":
                stat_bg = OPEN_BG
            elif state == "PENDING":
                stat_bg = PEND_BG
            elif state == "ABANDONED":
                stat_bg = ABANDONED_BG
            else:
                # CLOSED — colour by result
                stat_bg = LONG_BG if pl_val > 0 else SHORT_BG

            pl_col = (DIM       if pl_val_str == "—"
                      else LONG_COL  if pl_val > 0
                      else SHORT_COL)

            # ── Cells ─────────────────────────────────────────────────
            self._blit_col(surface, self.font_row,   time_str,                      DIM,    col_xs[0],  row_cy)
            self._blit_col(surface, self.font_row,   str(trade.uid),                DIM,    col_xs[1],  row_cy)
            self._blit_col(surface, self.font_row_b, str(trade.signal_agent_name),  WHITE,  col_xs[2],  row_cy)
            self._blit_col(surface, self.font_row_b, str(trade.ticker),             WHITE,  col_xs[3],  row_cy)
            self._tag     (surface, direction,        dir_bg,  col_xs[4], row_cy, dir_pill_w)
            self._blit_col(surface, self.font_row,   rr_str,                        DIM,    col_xs[5],  row_cy)
            self._blit_col(surface, self.font_row,   size_str,                      DIM,    col_xs[6],  row_cy)
            self._blit_col(surface, self.font_row,   entry_str,                     DIM,    col_xs[7],  row_cy)
            self._blit_col(surface, self.font_row,   sl_str,                        DIM,    col_xs[8],  row_cy)
            self._blit_col(surface, self.font_row,   tp_str,                        DIM,    col_xs[9],  row_cy)
            self._tag     (surface, state,            stat_bg, col_xs[10], row_cy, status_pill_w)
            self._blit_col(surface, self.font_row_b, pl_pct_str,                    pl_col, col_xs[11], row_cy)
            self._blit_col(surface, self.font_row_b, pl_val_str,                    pl_col, col_xs[12], row_cy)

            if j != MAX_ROWS - 1:
                pygame.draw.line(surface, TRACK_COL,
                                 (int(x + pad_x * 0.4), int(row_bot)),
                                 (int(x + W - pad_x * 0.4), int(row_bot)), 1)
