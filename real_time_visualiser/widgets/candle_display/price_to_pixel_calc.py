# -----------------------------------------------------------------------------------------------------------------------
#  Future-Ready Autonomous Crypto Trading Agent Laboratory (FRACTAL) : ACT3
#  Agent Training Area: environment_1
#  Reuse of this software or any components within without prior permission is strictly prohibited.
#  Ⓒ 2025 Robert Hannah - All rights reserved.
# ----------------------------------------------------------------------------------------------------------------------

# Standard

# Package

# Local


class PriceToPixelCalc:
    def __init__(self, pixel_min, pixel_max, price_min, price_max, zoom_factor=1.0):
        self._candle_upper_bound_px = pixel_min * 1.5
        self._candle_lower_bound_px = pixel_max * 0.94

        # For symmetric scaling
        center = (price_max + price_min) / 2
        half_range = (price_max - price_min) / 2
        new_half_range = half_range * zoom_factor  # or divide by zoom_factor to zoom in
        self.price_min = center - new_half_range
        self.price_max = center + new_half_range

        self.price_pixel_scale_factor = (
                (self._candle_upper_bound_px - self._candle_lower_bound_px) / (self.price_max - self.price_min))
        self.price_pixel_offset = self._candle_lower_bound_px - self.price_min * self.price_pixel_scale_factor

    def find_pixel_from_price(self, price) -> int:
        return price * self.price_pixel_scale_factor + self.price_pixel_offset

    def find_price_from_pixel(self, pixel) -> float:
        return (pixel - self.price_pixel_offset) / self.price_pixel_scale_factor

    def price_within_bounds(self, price) -> bool:
        return self.price_min * 0.94 < price < self.price_max * 1.06
