import math
import random
import time
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple

@dataclass
class SimTarget:
    id: int
    type_name: str
    x: float
    y: float
    speed: float
    altitude: float
    heading: float
    distance: float
    azimuth: float
    vx: float
    vy: float
    destroyed: bool = False
    
    # Tracking state
    p_param: float = 0.0
    time_to_impact: float = 0.0

@dataclass
class SimMissile:
    id: int
    target_id: int
    x: float
    y: float
    speed: float
    state: str = "launch"  # launch, flight, hit, miss
    trail: List[Tuple[float, float]] = field(default_factory=list)

class UprBackend:
    """
    FK-2000 Dolandyryş Paneli (Upravleniye) üçin Backend Logikasy.
    Hakyky radar, raketa we nyşan fizikasyny simulýasiýa edýär.
    """
    def __init__(self):
        # ── SISTEMA YAGDAYY ──
        self.state = {
            "boev_vkl": False,       # Боев вкл (Power)
            "bd": False,             # БД (Combat mode)
            "rlso": False,           # РЛСО вкл (Search radar)
            "rlsn": False,           # РЛСН вкл (Tracking radar)
            "oee": False,            # ОЭО вкл (Optical)
            "lpu_podg": False,       # Подг ЛПУ (Prepare Left)
            "ppu_podg": False,       # Подг ППУ (Prepare Right)
            "pusk": False,           # Пуск ракеты
        }
        
        # ── YARAG ──
        self.missiles_left = 6
        self.missiles_right = 6
        
        # ── FIZIKA WE NYSANLAR ──
        self.targets: List[SimTarget] = []
        self.missiles: List[SimMissile] = []
        self.explosions: List[Tuple[float, float, float]] = [] # x, y, radius
        
        # ── YZARLAMA (TRACKING) KANALLARY ──
        self.tgt1_id: Optional[int] = None
        self.tgt2_id: Optional[int] = None
        
        self.last_spawn_time = time.time()
        self.next_target_id = 1
        self.next_missile_id = 1
        
        self.center_x = 0
        self.center_y = 0
        self.max_radar_range = 45000  # 45km

    def toggle(self, key: str):
        if key == "boev_vkl":
            self.state["boev_vkl"] = not self.state["boev_vkl"]
            if not self.state["boev_vkl"]:
                # Eger tok öçse, hemme zat öçýär
                for k in self.state:
                    self.state[k] = False
                self.targets.clear()
                self.missiles.clear()
                self.tgt1_id = None
                self.tgt2_id = None
        elif self.state["boev_vkl"]:
            # Diňe tok bar bolsa beýlekiler işlär
            self.state[key] = not self.state[key]
            
            # Awtomatik ýagdaý üýtgeşmeleri
            if key == "rlso" and self.state["rlso"]:
                self.last_spawn_time = time.time() - 5 # Dessine nyşan çykar ýaly
            
    def fire_missile(self, channel: int):
        if not self.state["boev_vkl"] or not self.state["bd"]:
            return False
            
        target_id = self.tgt1_id if channel == 1 else self.tgt2_id
        if not target_id:
            return False
            
        # Raketa taýýarlyk we gor baly barlagy
        if channel == 1 and self.state["lpu_podg"] and self.missiles_left > 0:
            self.missiles_left -= 1
            self.state["lpu_podg"] = False
        elif channel == 2 and self.state["ppu_podg"] and self.missiles_right > 0:
            self.missiles_right -= 1
            self.state["ppu_podg"] = False
        else:
            return False

        # Raketa uçur
        self.missiles.append(SimMissile(
            id=self.next_missile_id,
            target_id=target_id,
            x=0, y=0,
            speed=1200 # m/s
        ))
        self.next_missile_id += 1
        return True

    def get_target_by_id(self, tid):
        for t in self.targets:
            if t.id == tid:
                return t
        return None

    def get_tgt1_data(self):
        if not self.state["rlsn"] or not self.tgt1_id:
            return None
        return self.get_target_by_id(self.tgt1_id)

    def get_tgt2_data(self):
        if not self.state["rlsn"] or not self.tgt2_id:
            return None
        return self.get_target_by_id(self.tgt2_id)

    def check_launch_allowed(self, target: SimTarget) -> bool:
        # RazrPusk (Разрешение Пуска) logikasy
        if target.distance < 25000 and target.distance > 1500:
            return True
        return False

    def update(self, dt: float):
        if not self.state["boev_vkl"]:
            return

        # 1. Nyşanlary döretmek (eger RLSO işleýän bolsa)
        if self.state["rlso"]:
            if time.time() - self.last_spawn_time > 8.0 and len(self.targets) < 5:
                self._spawn_target()
                self.last_spawn_time = time.time()

        # 2. Nyşanlary süýşürmek
        for t in self.targets:
            t.x += t.vx * dt
            t.y += t.vy * dt
            t.distance = math.sqrt(t.x**2 + t.y**2)
            t.azimuth = (math.degrees(math.atan2(t.x, -t.y)) + 360) % 360
            
            # P parametrs (Course parameter) = min distance to center
            # Yönekeýleşdirilen hasap:
            t.p_param = abs(t.x * t.vy - t.y * t.vx) / (t.speed + 0.1)
            
            if t.speed > 0:
                t.time_to_impact = t.distance / t.speed

            # Eger merkezden geçip gitse ýa-da gaty uzaklaşsa
            if t.distance > self.max_radar_range * 1.5:
                t.destroyed = True

        # Yzarlaýyş logikasy (RLSN)
        if self.state["rlsn"]:
            active_targets = [t for t in self.targets if not t.destroyed]
            if active_targets:
                if not self.tgt1_id and len(active_targets) > 0:
                    self.tgt1_id = active_targets[0].id
                if not self.tgt2_id and len(active_targets) > 1:
                    self.tgt2_id = active_targets[1].id
        else:
            self.tgt1_id = None
            self.tgt2_id = None

        # Arassala
        self.targets = [t for t in self.targets if not t.destroyed]
        if self.tgt1_id and not self.get_target_by_id(self.tgt1_id):
            self.tgt1_id = None
        if self.tgt2_id and not self.get_target_by_id(self.tgt2_id):
            self.tgt2_id = None

        # 3. Raketalary süýşürmek we degiş barlagy
        for m in self.missiles:
            if m.state != "launch" and m.state != "flight":
                continue
                
            target = self.get_target_by_id(m.target_id)
            if not target:
                m.state = "miss"
                continue

            m.state = "flight"
            # Pursue
            dx = target.x - m.x
            dy = target.y - m.y
            dist = math.sqrt(dx**2 + dy**2)
            
            if dist < 500: # Degdi (500 metr radiýusynda partlaýar)
                m.state = "hit"
                target.destroyed = True
                self.explosions.append((target.x, target.y, 0))
            else:
                m.x += (dx / dist) * m.speed * dt
                m.y += (dy / dist) * m.speed * dt
                if len(m.trail) == 0 or math.sqrt((m.trail[-1][0]-m.x)**2 + (m.trail[-1][1]-m.y)**2) > 500:
                    m.trail.append((m.x, m.y))
                    if len(m.trail) > 15:
                        m.trail.pop(0)

        # Partlamalary animirle
        new_exp = []
        for ex, ey, erad in self.explosions:
            if erad < 3000:
                new_exp.append((ex, ey, erad + 2000 * dt))
        self.explosions = new_exp

    def _spawn_target(self):
        angle = random.uniform(0, 2 * math.pi)
        distance = self.max_radar_range * random.uniform(0.9, 1.0)
        x = math.sin(angle) * distance
        y = -math.cos(angle) * distance
        
        speed = random.uniform(200, 400) # m/s
        altitude = random.uniform(500, 8000)
        
        dx = -x
        dy = -y
        dist = math.sqrt(dx**2 + dy**2)
        vx = (dx / dist) * speed
        vy = (dy / dist) * speed
        
        types = ["Вертолет", "Крыл. ракета", "Истребитель", "БПЛА"]
        
        t = SimTarget(
            id=self.next_target_id,
            type_name=random.choice(types),
            x=x, y=y,
            speed=speed,
            altitude=altitude,
            heading=math.degrees(angle),
            distance=distance,
            azimuth=math.degrees(angle),
            vx=vx, vy=vy
        )
        self.targets.append(t)
        self.next_target_id += 1
