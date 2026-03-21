# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
import math

# Package
import pygame

# Local
from real_time_visualiser.widgets.widget import Widget
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.utilities import *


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
        self._rebuild_fonts()

    def _rebuild_fonts(self):
        W = self._width
        self.font_s       = get_font(W / 30)
        self.font_s_bold  = get_font(W / 30, bold=True)
        self.font_m_bold  = get_font(W / 20, bold=True)
        self.font_m       = get_font(W / 20)
        self.font_l       = get_font(W / 7)
        self.font_xs      = get_font(W / 38)
        self.font_xs_bold = get_font(W / 38, bold=True)
        self.font_ring    = get_font(W / 24, bold=True)

    # ------------------------------------------------------------------
    #  Helpers
    # ------------------------------------------------------------------

    def _draw_arc_ring(
            self,
            surface: pygame.Surface,
            cx: float, cy: float,
            radius: float,
            fraction: float,
            track_colour: tuple,
            fill_colour: tuple,
            thickness: int = 6,
    ):
        STEPS       = 360
        start_angle = -math.pi / 2
        full_sweep  =  2 * math.pi

        for i in range(STEPS):
            a0 = start_angle + (i       / STEPS) * full_sweep
            a1 = start_angle + ((i + 1) / STEPS) * full_sweep
            pygame.draw.line(
                surface, track_colour,
                (cx + radius * math.cos(a0), cy + radius * math.sin(a0)),
                (cx + radius * math.cos(a1), cy + radius * math.sin(a1)),
                thickness,
            )

        filled = max(1, int(STEPS * min(fraction, 1.0)))
        for i in range(filled):
            a0 = start_angle + (i       / STEPS) * full_sweep
            a1 = start_angle + ((i + 1) / STEPS) * full_sweep
            pygame.draw.line(
                surface, fill_colour,
                (cx + radius * math.cos(a0), cy + radius * math.sin(a0)),
                (cx + radius * math.cos(a1), cy + radius * math.sin(a1)),
                thickness,
            )

    def _draw_horizontal_bar(
            self,
            surface: pygame.Surface,
            x: float, y: float,
            bar_w: float, bar_h: float,
            fraction: float,
            track_colour: tuple,
            fill_colour: tuple,
            radius: int = 4,
    ):
        pygame.draw.rect(surface, track_colour,
                         pygame.Rect(x, y, bar_w, bar_h), border_radius=radius)
        if fraction > 0:
            fill_w = max(bar_h, bar_w * min(fraction, 1.0))
            pygame.draw.rect(surface, fill_colour,
                             pygame.Rect(x, y, fill_w, bar_h), border_radius=radius)

    def _blit_centred(self, surface, font, text, colour, cx, cy):
        rendered = font.render(text, True, colour)
        surface.blit(rendered, rendered.get_rect(center=(int(cx), int(cy))))

    def _blit_right(self, surface, font, text, colour, rx, y):
        rendered = font.render(text, True, colour)
        surface.blit(rendered, rendered.get_rect(topright=(int(rx), int(y))))

    def _square_label(self, surface, font, text, colour, sq_colour, lx, cy):
        """Small filled square bullet + text, both vertically centred on cy."""
        sq_size = max(5, int(self.font_xs.size("A")[1] * 0.55))
        sq_y    = int(cy - sq_size / 2)
        pygame.draw.rect(surface, sq_colour,
                         pygame.Rect(int(lx), sq_y, sq_size, sq_size),
                         border_radius=1)
        label   = font.render(text, True, colour)
        label_y = int(cy - label.get_height() / 2)
        surface.blit(label, (int(lx) + sq_size + 5, label_y))

    def _divider(self, surface, x, y, W, pad_x, colour):
        pygame.draw.line(
            surface, colour,
            (int(x + pad_x * 1.5), int(y)),
            (int(x + W - pad_x * 1.5), int(y)),
            1,
        )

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

        if not (data.account_data and data.trade_overview):
            return

        x, y = self.get_position()

        # ── Layout budget (fractions of H, must sum to 1.0) ──────────
        SEC_TITLE   = 0.06   # widget title
        SEC_BALANCE = 0.22   # large £ figure + label
        SEC_BAR     = 0.11   # allocation bar + legend
        SEC_RINGS   = 0.32   # margin risk + leverage rings
        SEC_INFO    = 0.125   # notional exposure + margin note (between rings and trades)
        SEC_TRADES  = 0.17   # active / pending / long-short
        # Total       1.00

        # Pre-compute top-of-section y values
        def _sy(offset):
            return y + H * offset

        sy_title   = _sy(0)
        sy_balance = _sy(SEC_TITLE)
        sy_bar     = _sy(SEC_TITLE + SEC_BALANCE)
        sy_rings   = _sy(SEC_TITLE + SEC_BALANCE + SEC_BAR)
        sy_info    = _sy(SEC_TITLE + SEC_BALANCE + SEC_BAR + SEC_RINGS)
        sy_trades  = _sy(SEC_TITLE + SEC_BALANCE + SEC_BAR + SEC_RINGS + SEC_INFO)

        # Heights of each section
        h_title   = H * SEC_TITLE
        h_balance = H * SEC_BALANCE
        h_bar     = H * SEC_BAR
        h_rings   = H * SEC_RINGS
        h_info    = H * SEC_INFO
        h_trades  = H * SEC_TRADES

        pad_x = W / 26
        bar_x = x + pad_x * 1.5
        bar_w = W - pad_x * 3.0

        TRACK_COL    = (40, 44, 52)
        DIM          = LIGHT_GRAY
        LONG_COL     = GREEN
        SHORT_COL    = RED
        PENDING_COL  = PURPLE
        WARN_COL     = GOLD
        MARKER_COL   = GOLD
        NOTIONAL_COL = GOLD

        ad = data.account_data
        to = data.trade_overview

        total_val    = float(ad.total_account_value)
        available    = float(ad.account_value_available)
        in_trades    = float(ad.capital_deployed)
        in_trades_mg = float(ad.full_notional_exposure)
        used_margin  = float(ad.used_margin)
        margin_level = float(ad.margin_level)
        call_level   = float(ad.margin_call_level)
        leverage     = float(ad.current_leverage)
        unreal_pnl   = float(ad.unrealised_pnl)
        max_leverage = 10.0

        notional_exposure    = in_trades_mg
        call_equity_thresh   = used_margin * call_level

        active_count  = int(to.active_trade_count)
        pending_count = int(to.pending_trade_count)
        long_count    = int(to.long_trades_active_or_pending_count)
        short_count   = int(to.short_trades_active_or_pending_count)
        all_count     = int(to.all_trades_active_or_pending_count)
        val_active    = float(to.value_in_active_trades)
        val_pending   = float(to.value_in_pending_trades)

        traded_frac = in_trades / total_val if total_val else 0
        avail_frac  = available / total_val if total_val else 0

        danger_fraction = min(call_level / margin_level, 1.0) if margin_level > 0 else 1.0
        is_critical     = danger_fraction > 0.85
        is_danger       = danger_fraction > 0.6
        margin_col      = SHORT_COL if is_critical else WARN_COL if is_danger else LONG_COL

        # ── TITLE ─────────────────────────────────────────────────────
        # surf = self.font_m_bold.render("Account Overview", True, WHITE)
        # surface.blit(surf, (x + pad_x, int(sy_title + (h_title - surf.get_height()) / 2)))

        # ── BALANCE ───────────────────────────────────────────────────
        pnl_col  = LONG_COL if unreal_pnl >= 0 else SHORT_COL
        pnl_sign = "+" if unreal_pnl >= 0 else ""

        lbl  = self.font_s.render("Total Account Value", True, DIM)
        pnl  = self.font_xs.render(f"Unrealised  {pnl_sign}£{unreal_pnl:,.2f}", True, pnl_col)
        bal  = self.font_l.render(f"£{total_val:,.2f}", True, ACCENT)

        surface.blit(lbl, (int(bar_x), int(sy_balance)))
        surface.blit(pnl, (int(x + W - pad_x * 1.5 - pnl.get_width()), int(sy_balance + 2)))
        surface.blit(bal, (int(bar_x), int(sy_balance + lbl.get_height() + h_balance * 0.08)))

        # ── BAR ───────────────────────────────────────────────────────
        bar_h    = max(7, int(H * 0.017))
        bar_r    = bar_h // 2
        bar_y    = sy_bar + h_bar * 0.4

        surface.blit(self.font_xs.render("Capital Allocation", True, DIM),
                     (int(bar_x), int(sy_bar + h_bar * 0.04)))

        # Track + deployed fill
        self._draw_horizontal_bar(surface, bar_x, bar_y,
                                  bar_w, bar_h, 1.0, TRACK_COL, TRACK_COL, bar_r)
        self._draw_horizontal_bar(surface, bar_x, bar_y,
                                  bar_w, bar_h, traded_frac, TRACK_COL, ACCENT, bar_r)

        # Margin call pill marker
        call_frac  = max(0.0, min(1.0, call_equity_thresh / total_val)) if total_val else 0
        marker_px  = bar_x + bar_w * call_frac
        pill_w     = max(3, int(W * 0.006))
        pill_h     = bar_h + 8
        pygame.draw.rect(
            surface, MARKER_COL,
            pygame.Rect(int(marker_px - pill_w / 2), int(bar_y - 4), pill_w, pill_h),
            border_radius=pill_w // 2,
        )

        # Legend
        legend_cy = sy_bar + h_bar * 0.9
        self._square_label(surface, self.font_xs,
                           f"Deployed  £{in_trades:,.0f}  ({traded_frac * 100:.1f}%)",
                           DIM, ACCENT, bar_x, legend_cy)
        self._square_label(surface, self.font_xs,
                           f"Available  £{available:,.0f}  ({avail_frac * 100:.1f}%)",
                           DIM, TRACK_COL, bar_x + W * 0.42, legend_cy)

        # ── RINGS ─────────────────────────────────────────────────────
        ring_radius = min(W * 0.13, h_rings * 0.36) * 0.75
        ring_thick = max(5, int(ring_radius * 0.17))
        rings_cy = sy_rings + h_rings * 0.44
        label_cy = rings_cy + ring_radius + h_rings * 0.15

        cx_left = x + W * 0.18
        cx_centre = x + W * 0.5
        cx_right = x + W * 0.82

        # Left: margin risk
        self._draw_arc_ring(surface, cx_left, rings_cy, ring_radius,
                            danger_fraction, TRACK_COL, margin_col, ring_thick)
        self._blit_centred(surface, self.font_ring,
                           f"{danger_fraction * 100:.0f}%", WHITE, cx_left, rings_cy)
        self._blit_centred(surface, self.font_xs, "Margin Risk", DIM, cx_left, label_cy)

        # Centre: win rate
        MIN_SAMPLE = 10
        win_rate = float(to.win_rate)  # 0.0 – 1.0
        closed_trade_count = int(to.closed_trade_count)
        sufficient_sample = closed_trade_count >= MIN_SAMPLE
        win_col = (LONG_COL if win_rate >= 0.55 else
                   WARN_COL if win_rate >= 0.45 else
                   SHORT_COL) if sufficient_sample else DIM
        win_frac = win_rate if sufficient_sample else 0.0
        win_label = f"{win_rate * 100:.0f}%" if sufficient_sample else "—"

        self._draw_arc_ring(surface, cx_centre, rings_cy, ring_radius,
                            win_frac, TRACK_COL, win_col, ring_thick)
        self._blit_centred(surface, self.font_ring, win_label, WHITE, cx_centre, rings_cy)
        if not sufficient_sample:
            self._blit_centred(surface, self.font_xs,
                               f"n={closed_trade_count}", DIM,
                               cx_centre, rings_cy + ring_radius * 0.45)
        self._blit_centred(surface, self.font_xs, "Win Rate", DIM, cx_centre, label_cy)

        # Right: leverage
        lev_frac = min(leverage / max_leverage, 1.0)
        lev_col = SHORT_COL if leverage > 7 else WARN_COL if leverage > 4 else LONG_COL
        self._draw_arc_ring(surface, cx_right, rings_cy, ring_radius,
                            lev_frac, TRACK_COL, lev_col, ring_thick)
        self._blit_centred(surface, self.font_ring,
                           f"{leverage:.1f}×", WHITE, cx_right, rings_cy)
        self._blit_centred(surface, self.font_xs, "Leverage", DIM, cx_right, label_cy)

        # ── INFO (notional + margin note) ─────────────────────────────
        self._divider(surface, x, sy_info, W, pad_x, TRACK_COL)

        line_h     = self.font_xs.size("A")[1]
        info_pad   = (h_info - line_h * 2) / 3   # even spacing: gap / line / gap / line / gap

        notional_y = sy_info + info_pad
        note_y     = notional_y + line_h + info_pad

        notional_lbl = self.font_xs.render("Notional Exposure:", True, DIM)
        notional_val = self.font_xs_bold.render(
            f"£{notional_exposure:,.0f}  ({leverage:.1f}× leverage)", True, NOTIONAL_COL)
        surface.blit(notional_lbl, (int(bar_x), int(notional_y)))
        surface.blit(notional_val, (int(bar_x) + notional_lbl.get_width() + 6, int(notional_y)))

        note = (f"Margin Level  {margin_level:.1f}×    "
                f"Used Margin  £{used_margin:,.0f}    "
                f"Call at  £{call_equity_thresh:,.0f}")
        surface.blit(self.font_xs.render(note, True, DIM), (int(bar_x), int(note_y)))

        self._divider(surface, x, sy_trades, W, pad_x, TRACK_COL)

        # ── TRADES ────────────────────────────────────────────────────
        row_cy = sy_trades + h_trades * 0.28
        sub_cy = sy_trades + h_trades * 0.52
        lbl_cy = sy_trades + h_trades * 0.72

        col_centers = [x + W * 0.2, x + W * 0.5, x + W * 0.8]

        for (big, sub, lbl, col), cx in zip(
            [
                (str(active_count),  f"£{val_active:,.0f}",  "Active",  ACCENT),
                (str(pending_count), f"£{val_pending:,.0f}", "Pending", PENDING_COL),
            ],
            col_centers,
        ):
            self._blit_centred(surface, self.font_m_bold, big, col,  cx, row_cy)
            self._blit_centred(surface, self.font_xs,     sub, DIM,  cx, sub_cy)
            self._blit_centred(surface, self.font_xs,     lbl, DIM,  cx, lbl_cy)

        # Long/Short bar
        cx_ls    = col_centers[2]
        ls_bar_w = W * 0.18
        ls_bar_h = int(h_trades * 0.08)
        ls_bx    = cx_ls - ls_bar_w / 2
        long_frac = long_count / all_count if all_count else 0

        self._draw_horizontal_bar(surface, ls_bx, sy_trades + h_trades * 0.25,
                                  ls_bar_w, ls_bar_h, 1.0, SHORT_COL, SHORT_COL)
        self._draw_horizontal_bar(surface, ls_bx, sy_trades + h_trades * 0.25,
                                  ls_bar_w, ls_bar_h, long_frac, SHORT_COL, LONG_COL)

        surface.blit(
            self.font_xs_bold.render(f"L {long_count}", True, LONG_COL),
            (int(ls_bx + 4), int(sy_trades + h_trades * 0.44)),
        )
        self._blit_right(
            surface, self.font_xs_bold, f"S {short_count}", SHORT_COL,
            ls_bx + ls_bar_w - 4, int(sy_trades + h_trades * 0.44),
        )
        self._blit_centred(surface, self.font_xs, "Long / Short", DIM, cx_ls, lbl_cy)