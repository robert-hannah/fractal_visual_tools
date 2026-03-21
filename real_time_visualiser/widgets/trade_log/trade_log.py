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
from real_time_visualiser.utilities import *

MAX_ROWS     = 6
ROW_COLS     = ["Time", "Pair", "Dir", "Amount", "Entry", "S/L", "T/P", "Status", "P/L %", "P/L £"]
COL_WEIGHTS  = [1.2, 1.1, 0.6, 1.0, 1.1, 1.1, 1.1, 1.0, 0.9, 1.0]  # relative column widths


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
        self.font_title = get_font(H / 8, bold=True)
        self.font_header = get_font(H / 10, bold=True)
        self.font_row = get_font(H / 11)
        self.font_row_b = get_font(H / 11, bold=True)
        self.font_tag = get_font(H / 12, bold=True)

    # ------------------------------------------------------------------
    #  Helpers
    # ------------------------------------------------------------------

    def _col_xs(self, x: float, pad_x: float) -> list[float]:
        """Return the left-edge x coordinate for each column."""
        usable     = self._width - pad_x * 2
        total_w    = sum(COL_WEIGHTS)
        xs         = []
        cursor     = x + pad_x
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
        """Pill tag with fixed width so all tags in a column are the same length."""
        rendered = self.font_tag.render(text, True, WHITE)
        rw, rh = rendered.get_size()
        rect = pygame.Rect(
            int(lx),
            int(cy - rh / 2 - pad_y),
            fixed_w,
            rh + pad_y * 2,
        )
        pygame.draw.rect(surface, bg, rect, border_radius=radius)
        # Centre text within the fixed-width pill
        text_x = int(lx + (fixed_w - rw) / 2)
        surface.blit(rendered, (text_x, int(cy - rh / 2)))

    def _blit_col(
            self,
            surface: pygame.Surface,
            font,
            text: str,
            colour: tuple,
            lx: float,
            cy: float,
    ):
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

        x, y   = self.get_position()
        pad_x = W / 80
        pad_y = H / 10

        # Fixed pill widths — wide enough for the longest value in each column
        dir_pill_w = int(self.font_tag.size("SHORT")[0] + 16)
        status_pill_w = int(self.font_tag.size("PENDING")[0] + 16)

        TRACK_COL   = (40, 44, 52)
        DIM         = (100, 110, 125)
        LONG_COL    = (72, 199, 142)
        SHORT_COL   = (255, 100, 100)
        LONG_BG     = (72, 199, 142, 30)
        SHORT_BG    = (255, 100, 100, 30)
        PENDING_COL = (200, 160, 60)
        PENDING_BG  = (200, 160, 60, 30)
        OPEN_COL    = (140, 180, 220)
        OPEN_BG     = (140, 180, 220, 30)
        ROW_ALT_BG  = (35, 38, 46)

        # ── Column headers ────────────────────────────────────────────
        header_y  = y + pad_y
        col_xs    = self._col_xs(x, pad_x)

        for i, label in enumerate(ROW_COLS):
            self._blit_col(surface, self.font_header, label, DIM, col_xs[i], header_y)

        # Header underline
        line_y = header_y + self.font_header.size("A")[1] * 0.75
        pygame.draw.line(
            surface, TRACK_COL,
            (int(x + pad_x), int(line_y)),
            (int(x + W - pad_x), int(line_y)),
            1,
        )

        # ── Rows ──────────────────────────────────────────────────────
        dummy_trades = [
            ("14:32:01", "BTC/USD", "LONG", "£1,200", "96,450.00", "95,000.00", "98,500.00", "OPEN", "+1.24%",
             "£14.88"),
            ("14:28:44", "ETH/USD", "SHORT", "£800", "3,412.00", "3,450.00", "3,350.00", "OPEN", "-0.31%", "-£2.48"),
            ("14:15:22", "BTC/USD", "LONG", "£2,000", "95,800.00", "—", "—", "PENDING", "—", "—"),
            ("13:58:10", "SOL/USD", "SHORT", "£500", "187.42", "190.00", "182.00", "CLOSED", "-1.87%", "-£9.35"),
            ("13:41:05", "ETH/USD", "LONG", "£1,500", "3,388.50", "3,360.00", "3,440.00", "CLOSED", "+1.52%",
             "+£22.80"),
            ("13:20:33", "BTC/USD", "SHORT", "£1,000", "96,100.00", "96,500.00", "95,200.00", "CLOSED", "+0.94%",
             "+£9.40"),
        ]

        row_h = (H - pad_y * 1.4) / (MAX_ROWS + 1)
        row_start = header_y + row_h * 0.6

        for j, (time, pair, direction, amount, entry, sl, tp, status, pl_pct, pl_gbp) in enumerate(dummy_trades):

            row_cy = row_start + row_h * (j + 1)
            row_top = row_cy - row_h * 0.48
            row_bot = row_cy + row_h * 0.48

            # Alternating row background
            if j % 2 == 0:
                pygame.draw.rect(
                    surface, ROW_ALT_BG,
                    pygame.Rect(int(x + pad_x * 0.4), int(row_top),
                                int(W - pad_x * 0.8), int(row_bot - row_top)),
                    border_radius=4,
                )

            dir_col = LONG_COL if direction == "LONG" else SHORT_COL
            dir_bg = (40, 80, 60) if direction == "LONG" else (80, 40, 40)

            if status == "OPEN":
                stat_col, stat_bg = OPEN_COL, OPEN_BG
            elif status == "PENDING":
                stat_col, stat_bg = PENDING_COL, PENDING_BG
            elif "+" in pl_gbp:
                stat_col, stat_bg = LONG_COL, LONG_BG
            else:
                stat_col, stat_bg = SHORT_COL, SHORT_BG

            pl_col = (DIM if pl_pct == "—"
                      else LONG_COL if "+" in pl_pct
            else SHORT_COL)

            self._blit_col(surface, self.font_row, time, DIM, col_xs[0], row_cy)
            self._blit_col(surface, self.font_row_b, pair, WHITE, col_xs[1], row_cy)
            self._tag(surface, direction, dir_bg,   col_xs[2], row_cy, fixed_w=dir_pill_w)
            self._blit_col(surface, self.font_row, amount, DIM, col_xs[3], row_cy)
            self._blit_col(surface, self.font_row, entry, DIM, col_xs[4], row_cy)
            self._blit_col(surface, self.font_row, sl, DIM, col_xs[5], row_cy)
            self._blit_col(surface, self.font_row, tp, DIM, col_xs[6], row_cy)
            self._tag(surface, status,    stat_bg,  col_xs[7], row_cy, fixed_w=status_pill_w)
            self._blit_col(surface, self.font_row_b, pl_pct, pl_col, col_xs[8], row_cy)
            self._blit_col(surface, self.font_row_b, pl_gbp, pl_col, col_xs[9], row_cy)

            if j != len(dummy_trades) - 1:
                pygame.draw.line(
                    surface, TRACK_COL,
                    (int(x + pad_x * 0.4), int(row_bot)),
                    (int(x + W - pad_x * 0.4), int(row_bot)),
                    1,
                )
