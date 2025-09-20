# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  FractalVisualTools: Iteration 1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard
from queue import Queue

# Package
import pygame

# Local
from package.pygame.internal_types.data import Data
from package.pygame.widgets.candle_display.candle_display import CandleDisplay
from package.pygame.widgets.spacer import Spacer
from package.pygame.utilities.colours import *
from package.pygame.internal_types.candle import Candle

# Consts
ASPECT_RATIO = 16 / 10
INITIAL_WIDTH = 1800
INITIAL_HEIGHT = int(INITIAL_WIDTH / ASPECT_RATIO)
RESIZE_STEP = 200
MAX_WIDTH = 2150
MIN_WIDTH = 800


class Window:
    def __init__(self, test_candles: list[Candle] | None = None):
        pygame.init()
        pygame.display.set_caption("FRACTAL Live Chart")
        self._screen = pygame.display.set_mode((INITIAL_WIDTH, INITIAL_HEIGHT))
        self._clock = pygame.time.Clock()
        self._running = True
        self._data = Data()
        self._queue = Queue()

        if test_candles:
            self.update_queue(test_candles)

        self.render_loop()

    def render_loop(self):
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

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self._running = False

            # Grab latest data if available
            while not self._queue.empty():
                self._data = Data(self._queue.get())

            # Draw widgets to canvas
            if self._data:
                widgets = [
                    CandleDisplay(
                        self._data, current_width, current_height, 25, 1, 74.5, 80
                    ),
                    Spacer(current_width, current_height, 0.5, 1, 24, 98),
                    Spacer(current_width, current_height, 25, 82, 74.5, 17),
                ]
                for widgets in widgets:
                    widgets.draw(self._screen, (current_width, current_height))

            pygame.display.flip()
            self._clock.tick(30)
        pygame.quit()

    def stop(self):
        self._running = False

    def update_queue(self, new_data):
        self._queue.put(new_data)
