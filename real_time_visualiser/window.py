# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from queue import Queue
from threading import Thread

# Package
import pygame

# Local
from real_time_visualiser.internal_types.data import Data
from real_time_visualiser.widgets.candle_display.candle_display import CandleDisplay
from real_time_visualiser.widgets.timescale_selector.timescale_selector import TimescaleSelector
from real_time_visualiser.widgets.spacer import Spacer
from real_time_visualiser.internal_types.candle import Candle
from real_time_visualiser.utilities.colours import *

# Consts
ASPECT_RATIO = 16 / 10
INITIAL_WIDTH = 1800
INITIAL_HEIGHT = int(INITIAL_WIDTH / ASPECT_RATIO)
RESIZE_STEP = 200
MAX_WIDTH = 2150
MIN_WIDTH = 800


class Window:
    def __init__(self, test_candles: list[Candle] | None = None):
        self._running = True
        self._data = Data()
        self._queue = Queue()
        self.thread = Thread(target=self._render_loop, daemon=True)

        if test_candles:
            self.update_queue(test_candles)

        self.thread.start()

    def _render_loop(self):
        pygame.init()
        pygame.display.set_caption("FRACTAL Live Chart")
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

            # Generate widgets
            widgets = \
                [
                    Spacer(current_width, current_height, 0.5, 1, 99, 4),
                    CandleDisplay(
                        current_width, current_height, 25, 6, 74.5, 75
                    ),
                    Spacer(current_width, current_height, 0.5, 6, 24, 25),
                    TimescaleSelector(
                        current_width, current_height, 0.5, 32, 24, 5,
                        self._data
                    ),
                    Spacer(current_width, current_height, 0.5, 38, 24, 43),
                    Spacer(current_width, current_height, 0.5, 82, 99, 17),
                ]

            # Grab latest data if available
            if not self._queue.empty():
                self._data.populate_from_fractal(self._queue.get())

            # Draw widgets with data
            for widget in widgets:
                widget.draw(self._screen, (current_width, current_height), data=self._data)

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

    def update_queue(self, new_data):
        self._queue.put(new_data)
        # print("Candles updated")
