# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Copyright (c) 2025 Robert Hannah
#  SPDX-License-Identifier: Apache-2.0
# -----------------------------------------------------------------------------------------------------------------------

# Standard
from queue import Queue
from threading import Thread
from pathlib import Path
import os

# Package
import pygame

# Local
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.widgets import *
from real_time_visualiser.utilities.colours import *

# Consts
ASPECT_RATIO = 16 / 10
INITIAL_WIDTH = 1800
INITIAL_HEIGHT = int(INITIAL_WIDTH / ASPECT_RATIO)
RESIZE_STEP = 200
MAX_WIDTH = 2150
MIN_WIDTH = 800


class Window:
    def __init__(self):
        self._running = True
        self._data = Data()
        self._queue = Queue()
        self.thread = Thread(target=self._render_loop, daemon=True)
        self.thread.start()
        self.candle_zoom_factor = 1.0

    def _render_loop(self):
        # Centre on the primary display by default. Set SDL_VIDEO_WINDOW_POS
        # ("<x>,<y>") before calling start_visual() to place the window
        # yourself — useful for parking it on a second monitor.
        if "SDL_VIDEO_WINDOW_POS" not in os.environ:
            os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
        pygame.init()
        pygame.display.set_caption("FRACTAL Live Viewer")
        icon = pygame.image.load(Path(__file__).resolve().parent / "FRACTAL_logo.png")
        pygame.display.set_icon(icon)
        self._screen = pygame.display.set_mode((INITIAL_WIDTH, INITIAL_HEIGHT))
        self._clock = pygame.time.Clock()

        while self._running:
            # Clear the previous frame
            self._screen.fill(color=DARK_BG)

            # Handle resizes
            keys = pygame.key.get_pressed()
            current_width, current_height = self._screen.get_size()
            if keys[pygame.K_UP]:
                current_width = min(MAX_WIDTH, current_width + RESIZE_STEP)
                current_height = int(current_width / ASPECT_RATIO)
                self._screen = pygame.display.set_mode((current_width, current_height))
            elif keys[pygame.K_DOWN]:
                current_width = max(MIN_WIDTH, current_width - RESIZE_STEP)
                current_height = int(current_width / ASPECT_RATIO)
                self._screen = pygame.display.set_mode((current_width, current_height))
            elif keys[pygame.K_RIGHT]:
                self.candle_zoom_factor = self.candle_zoom_factor - 0.5 if self.candle_zoom_factor > 1 else 1
            elif keys[pygame.K_LEFT]:
                self.candle_zoom_factor += 0.5

            # Generate widgets
            widgets = \
                [
                    Header(current_width, current_height, 0.5, 1, 99, 4),
                    AccountOverview(
                        current_width, current_height, 0.5, 6, 24, 35
                    ),
                    TimescaleSelector(
                        current_width, current_height, 0.5, 42, 24, 5,
                        self._data
                    ),
                    FeatureKey(
                        current_width, current_height, 0.5, 48, 24, 33,
                        self._data
                    ),
                    CandleDisplay(
                        current_width, current_height, 25, 6, 74.5, 75,
                        self._data
                    ),
                    TradeLog(current_width, current_height, 0.5, 82, 99, 17)
                ]

            # Grab latest data if available
            if not self._queue.empty():
                self._data.populate_from_fractal(self._queue.get())

            # Draw widgets with data
            for widget in widgets:
                widget.draw(
                    self._screen,
                    (current_width, current_height),
                    data=self._data,
                    candle_zoom_factor=self.candle_zoom_factor
                )

            # Handle events - done down here so widgets can draw and update first
            for event in pygame.event.get():
                if event.type == pygame.MOUSEBUTTONDOWN:
                    for widget in widgets:
                        widget.on_click(event)

                if event.type == pygame.QUIT:
                    self._running = False

            pygame.display.flip()
            self._clock.tick(30)
        pygame.quit()

    def stop(self):
        self._running = False

    def is_running(self) -> bool:
        return self._running

    def update_queue(self, candles, features, account_data, trade_overview, trade_log):
        data_dict = {
            "candles": candles,
            "features": features,
            "account_data": account_data,
            "trade_overview": trade_overview,
            "trade_log": trade_log
        }
        self._queue.put(data_dict)
        # print("Candles updated")
