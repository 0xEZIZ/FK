import math
import time
from typing import List, Tuple, Optional
from dataclasses import dataclass, field


@dataclass
class RadarConfig:
    range_km: float = 45.0
    range_rings: int = 5
    center_x: float = 0.0
    center_y: float = 0.0
    sweep_speed_rpm: float = 12.0
    background_color: str = "#000B14"
    grid_color: str = "#0A3D5C"
    ring_color: str = "#0A5C8C"
    sweep_color: str = "#00D4FF"
    sweep_opacity: float = 0.25
    crosshair_color: str = "#00D4FF"
    text_color: str = "#00D4FF"
    target_colors: dict = field(default_factory=lambda: {
        "critical": "#FF1744",
        "high": "#FF9100",
        "medium": "#FFEA00",
        "low": "#00E676",
    })


class RadarEngine:
    def __init__(self, config: Optional[RadarConfig] = None):
        self.config = config or RadarConfig()
        self._sweep_angle: float = 0.0
        self._last_timestamp = time.time()

    def update(self) -> float:
        now = time.time()
        dt = now - self._last_timestamp
        self._last_timestamp = now
        rpm = self.config.sweep_speed_rpm
        deg_per_sec = rpm * 360.0 / 60.0
        self._sweep_angle = (self._sweep_angle + deg_per_sec * dt) % 360.0
        return self._sweep_angle

    def get_sweep_angle(self) -> float:
        return self._sweep_angle

    def get_rings(self) -> List[float]:
        max_range = self.config.range_km
        count = self.config.range_rings
        return [max_range * (i + 1) / count for i in range(count)]

    def get_ring_radii(self, view_size: float) -> List[float]:
        max_radius = view_size * 0.42
        rings = self.get_rings()
        max_range = self.config.range_km
        return [r / max_range * max_radius for r in rings]

    def target_to_screen(
        self, target_x: float, target_y: float,
        view_size: float
    ) -> Tuple[float, float]:
        max_range_m = self.config.range_km * 1000.0
        max_radius = view_size * 0.42
        cx = view_size / 2.0
        cy = view_size / 2.0

        scale = max_radius / max_range_m
        sx = cx + target_x * scale
        sy = cy - target_y * scale
        return (sx, sy)

    def world_to_polar(self, x: float, y: float) -> Tuple[float, float, float]:
        distance = math.sqrt(x**2 + y**2)
        azimuth = math.degrees(math.atan2(x, y)) % 360
        return (distance, azimuth, math.degrees(math.atan2(y, x)))

    def is_in_range(self, distance_m: float) -> bool:
        return distance_m <= self.config.range_km * 1000.0
