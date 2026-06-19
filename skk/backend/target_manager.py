import random
import math
import time
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class ThreatLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EngagementStatus(Enum):
    NONE = "none"
    TRACKING = "tracking"
    ENGAGED = "engaged"
    DESTROYED = "destroyed"


class TargetType(Enum):
    FIGHTER = "Fighter"
    BOMBER = "Bomber"
    CRUISE_MISSILE = "Cruise Missile"
    DRONE = "Drone"
    HELICOPTER = "Helicopter"
    BALLISTIC_MISSILE = "Ballistic Missile"
    UNKNOWN = "Unknown"


@dataclass
class Target:
    id: int
    target_type: TargetType
    x: float
    y: float
    speed: float
    altitude: float
    azimuth: float
    distance: float
    heading: float
    threat: ThreatLevel
    status: EngagementStatus = EngagementStatus.NONE
    detected_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.target_type.value,
            "x": round(self.x, 1),
            "y": round(self.y, 1),
            "speed": round(self.speed, 1),
            "altitude": round(self.altitude, 1),
            "azimuth": round(self.azimuth, 1),
            "distance": round(self.distance, 1),
            "heading": round(self.heading, 1),
            "threat": self.threat.value,
            "status": self.status.value,
        }


class TargetManager:
    def __init__(self):
        self._targets: dict[int, Target] = {}
        self._next_id = 1
        self._last_update = time.time()

    def add_random_target(self) -> Target:
        target_type = random.choice(list(TargetType))
        distance = random.uniform(5000, 45000)
        azimuth = random.uniform(0, 360)
        heading = random.uniform(0, 360)
        speed = random.uniform(100, 900)
        altitude = random.uniform(200, 12000)

        x = distance * math.sin(math.radians(azimuth))
        y = distance * math.cos(math.radians(azimuth))

        threat_roll = random.random()
        if threat_roll < 0.2:
            threat = ThreatLevel.CRITICAL
        elif threat_roll < 0.45:
            threat = ThreatLevel.HIGH
        elif threat_roll < 0.7:
            threat = ThreatLevel.MEDIUM
        else:
            threat = ThreatLevel.LOW

        target = Target(
            id=self._next_id,
            target_type=target_type,
            x=x, y=y,
            speed=speed,
            altitude=altitude,
            azimuth=azimuth,
            distance=distance,
            heading=heading,
            threat=threat,
        )
        self._targets[self._next_id] = target
        self._next_id += 1
        return target

    def remove_target(self, target_id: int) -> bool:
        if target_id in self._targets:
            del self._targets[target_id]
            return True
        return False

    def update(self, dt: float):
        now = time.time()
        dt = now - self._last_update
        self._last_update = now

        remove_ids = []
        for tid, target in self._targets.items():
            if target.status == EngagementStatus.DESTROYED:
                remove_ids.append(tid)
                continue

            dx = target.speed * dt * math.sin(math.radians(target.heading))
            dy = target.speed * dt * math.cos(math.radians(target.heading))
            target.x += dx
            target.y += dy
            target.distance = math.sqrt(target.x**2 + target.y**2)
            target.azimuth = math.degrees(math.atan2(target.x, target.y)) % 360

            if target.distance > 60000:
                remove_ids.append(tid)

        for tid in remove_ids:
            del self._targets[tid]

    def get_targets(self) -> List[Target]:
        return list(self._targets.values())

    def get_targets_sorted_by_distance(self) -> List[Target]:
        return sorted(self._targets.values(), key=lambda t: t.distance)

    def get_target_count(self) -> int:
        return len(self._targets)

    def clear(self):
        self._targets.clear()
