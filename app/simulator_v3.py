"""
FK-2000 Howa Goranyş Simulýatory V3
=====================================
Professional derejeli harby simulýator.
BlueSky (howa hereket), Boomslang C2 (karar kabul ediş),
Missile-Command (intercept fizikasy) integrasiýa edildi.

Aşgabat regionynda ýerleşýän FK-2000 howa goranyş ulgamy.
"""

import tkinter as tk
import math
import random
import time
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from app.theme import COLORS, FONTS

# ══════════════════════════════════════════════════════════
#  KONFIGURASIYA
# ══════════════════════════════════════════════════════════

# Aşgabat koordinatlary (merkez)
ASHGABAT_LAT = 37.9601
ASHGABAT_LON = 58.3261

# FK-2000 tehniki parametrler (real maglumatlardan)
FK2000_PARAMS = {
    "missile_range_max": 25000,      # 25 km
    "missile_range_min": 1200,       # 1.2 km
    "missile_altitude_max": 12000,   # 12 km
    "missile_altitude_min": 15,      # 15 m
    "gun_range": 1500,               # 1.5 km
    "gun_altitude_max": 1500,        # 1.5 km
    "missile_count": 12,             # 12 sany raketa
    "gun_ammo": 1400,                # 1400 ok
    "detection_range": 45000,        # 45 km (RLSN)
    "tracking_range": 25000,         # 25 km (RLSO)
    "reaction_time": 2,              # 2 sekunt
    "simultaneous_targets": 4,       # 4 nyşan bir wagtda
    "missile_kill_prob": 0.78,       # 78% ýok ediş
    "gun_kill_prob": 0.50,           # 50% ýok ediş
    "missile_speed": 1200,           # m/s (raketanyň tizligi)
}

# Gorag zolagynyň merkezleri (Aşgabat töweregi - real maglumatlar)
DEFENSE_POSITIONS = {
    "gurtly": {
        "name": "Gurtly diwiziony",
        "system": "S-125M1 + FK-2000",
        "sector": (330, 70),
        "area_ha": 44.2,
        "since": "Mart 2006",
        "description": "Aşgabadyň günbatarynda. FK-2000 toplumy hem şu ýerde.",
        "map_x": 0.35,  # Kartadaky otnositel pozisiýa (0-1)
        "map_y": 0.55,
    },
    "babarap": {
        "name": "Babarap diwiziony",
        "system": "S-125M1",
        "sector": (230, 85),
        "area_ha": 32.5,
        "since": "1 Iýun 2004",
        "description": "Aşgabadyň gündogarynda, 11-nji şäherçe.",
        "map_x": 0.72,
        "map_y": 0.45,
    },
    "11shaherce": {
        "name": "11-nji şäherçe diwiziony",
        "system": "S-125M1 + FK-2000",
        "sector": (95, 285),
        "area_ha": 21.0,
        "since": "Mart 2006",
        "description": "Aşgabadyň demirgazyk-gündogarynda. FK-2000 bar.",
        "map_x": 0.65,
        "map_y": 0.35,
    },
    "akdepe": {
        "name": "Akdepe diwiziony",
        "system": "Peçora-2M",
        "sector": (145, 290),
        "area_ha": 21.0,
        "since": "Noýabr 2018",
        "description": "Aşgabadyň demirgazyk-günbatarynda.",
        "map_x": 0.30,
        "map_y": 0.30,
    },
    "gami": {
        "name": "Gämi diwiziony",
        "system": "Peçora-2BM",
        "sector": (340, 155),
        "area_ha": 36.0,
        "since": "Maý 2016",
        "description": "Aşgabadyň günortasynda, Köpetdag eteginde.",
        "map_x": 0.55,
        "map_y": 0.72,
    },
}

# Howp görnüşleri (BlueSky-dan ylham)
THREAT_TYPES = {
    "cruise_missile": {
        "name_tm": "Ganatly raketa",
        "name_ru": "Крылатая ракета",
        "speed_range": (250, 350),     # m/s
        "altitude_range": (50, 500),    # m (pes beýiklik)
        "rcs": 0.1,                     # Radar kesim meýdany (m²)
        "threat_level": 5,              # Iň ýokary howp
        "maneuver": 0.3,               # Manevr mümkinçiligi
        "icon": ">>",
    },
    "fighter_jet": {
        "name_tm": "Söweş uçary",
        "name_ru": "Истребитель",
        "speed_range": (300, 700),
        "altitude_range": (3000, 12000),
        "rcs": 3.0,
        "threat_level": 4,
        "maneuver": 0.7,
        "icon": "^",
    },
    "uav": {
        "name_tm": "Pilotsyz uçar (UUA)",
        "name_ru": "БПЛА",
        "speed_range": (50, 150),
        "altitude_range": (500, 5000),
        "rcs": 0.05,
        "threat_level": 3,
        "maneuver": 0.5,
        "icon": "~",
    },
    "helicopter": {
        "name_tm": "Dikuçar",
        "name_ru": "Вертолёт",
        "speed_range": (60, 100),
        "altitude_range": (30, 2000),
        "rcs": 5.0,
        "threat_level": 3,
        "maneuver": 0.8,
        "icon": "+",
    },
    "ballistic_missile": {
        "name_tm": "Ballistik raketa",
        "name_ru": "Баллистическая ракета",
        "speed_range": (800, 2000),
        "altitude_range": (5000, 15000),
        "rcs": 0.3,
        "threat_level": 5,
        "maneuver": 0.1,
        "icon": "!",
    },
    "bomb": {
        "name_tm": "Dolandyrylýan bomba",
        "name_ru": "Управляемая бомба",
        "speed_range": (200, 400),
        "altitude_range": (2000, 8000),
        "rcs": 0.2,
        "threat_level": 4,
        "maneuver": 0.2,
        "icon": "*",
    },
}


# ══════════════════════════════════════════════════════════
#  MAGLUMAT MODELLERI
# ══════════════════════════════════════════════════════════

@dataclass
class AirTarget:
    """Howa nyşany (BlueSky konseptinden)."""
    id: int
    target_type: str
    x: float  # Ekran X
    y: float  # Ekran Y
    speed: float  # m/s
    altitude: float  # metr
    heading: float  # dereje (0=demirgazyk)
    distance: float  # metr (FK-2000-den aralygy)
    azimuth: float  # dereje
    rcs: float  # Radar kesim meýdany
    threat_level: int  # 1-5
    maneuver_factor: float
    detected: bool = False
    tracked: bool = False
    locked: bool = False
    destroyed: bool = False
    evading: bool = False
    time_to_impact: float = 0.0  # sekunt
    vx: float = 0.0
    vy: float = 0.0


@dataclass
class Missile:
    """FK-2000 raketa (Missile-Command konseptinden)."""
    id: int
    x: float
    y: float
    target_id: int
    target_x: float
    target_y: float
    speed: float
    active: bool = True
    trail: List[Tuple[float, float]] = field(default_factory=list)
    launch_time: float = 0.0


@dataclass
class Explosion:
    """Partlama effekti."""
    x: float
    y: float
    radius: float = 0.0
    max_radius: float = 30.0
    expanding: bool = True
    alpha: float = 1.0


# ══════════════════════════════════════════════════════════
#  HOWP BAHALANDYRMA MODULY (Boomslang C2-den)
# ══════════════════════════════════════════════════════════

class ThreatAssessment:
    """
    C2 Howp Bahalandyrma Ulgamy.
    Boomslang C2 Simulator konseptinden ylham alyndy.
    Howplary bahalandyrýar we ileri tutulýanlary kesgitleýär.
    """

    @staticmethod
    def calculate_threat_score(target: AirTarget) -> float:
        """
        Howp balyny hasaplamak.
        Faktorlar:
        - Aralyk (ýakyn = has howply)
        - Tizlik (tiz = has howply)
        - Beýiklik (pes = has howply, radarda kyn)
        - Nyşan görnüşi (howp derejesi)
        - Wagta täsir (impact time)
        """
        # Aralyk faktory (0-1, ýakyn = 1)
        distance_factor = max(0, 1 - (target.distance / FK2000_PARAMS["detection_range"]))

        # Tizlik faktory
        max_speed = 2000
        speed_factor = min(1.0, target.speed / max_speed)

        # Beýiklik faktory (pes = has howply)
        alt_factor = max(0, 1 - (target.altitude / 12000))

        # Görnüş faktory
        type_factor = target.threat_level / 5.0

        # Wagt faktory (ýakyn wagtda gelmek = howply)
        if target.speed > 0:
            time_to_impact = target.distance / target.speed
            time_factor = max(0, 1 - (time_to_impact / 120))  # 2 minut çäk
        else:
            time_factor = 0

        # Agramly jemi
        score = (
            distance_factor * 0.30 +
            speed_factor * 0.15 +
            alt_factor * 0.10 +
            type_factor * 0.25 +
            time_factor * 0.20
        )

        return round(score * 100, 1)

    @staticmethod
    def prioritize_targets(targets: List[AirTarget]) -> List[AirTarget]:
        """Nyşanlary howp derejesine görä tertiplemek."""
        scored = [(t, ThreatAssessment.calculate_threat_score(t)) for t in targets if not t.destroyed]
        scored.sort(key=lambda x: x[1], reverse=True)
        return [t for t, _ in scored]

    @staticmethod
    def recommend_weapon(target: AirTarget) -> str:
        """Ýarag maslahatyny bermek."""
        if target.distance <= FK2000_PARAMS["gun_range"]:
            return "GUN"  # Puşka (ýakyn aralyk)
        elif target.distance <= FK2000_PARAMS["missile_range_max"]:
            return "MISSILE"  # Raketa
        else:
            return "WAIT"  # Garaşmak (aralyk uzak)

    @staticmethod
    def calculate_intercept_point(target: AirTarget, missile_speed: float) -> Tuple[float, float, float]:
        """
        Intercept nokadyny hasaplamak.
        Nyşanyň tizligini we uguryny göz öňünde tutup,
        raketanyň duşuşjak ýerini hasaplaýar.
        """
        # Nyşanyň geljekki pozisiýasyny hasapla (pursuit-curve)
        if target.speed > 0 and missile_speed > 0:
            # Raketa nyşandan 3-4x çalt → gysga wagt
            closing_speed = missile_speed + target.speed * 0.5
            if closing_speed > 0:
                t_intercept = target.distance / closing_speed
            else:
                t_intercept = 1.0
            t_intercept = max(0.1, min(t_intercept, 30.0))
            # Geljekki pozisiýa (nyşanyň tizligini + manevr goşmak)
            future_x = target.x + target.vx * t_intercept * 8
            future_y = target.y + target.vy * t_intercept * 8
            return (future_x, future_y, t_intercept)
        return (target.x, target.y, 0)


# ══════════════════════════════════════════════════════════
#  HOWA HEREKET GENERATORY (BlueSky-dan)
# ══════════════════════════════════════════════════════════

class AirTrafficGenerator:
    """
    Howa hereket generatory.
    BlueSky simulýator konseptinden ylham alyndy.
    Real howa howplaryny generirleýär.
    """

    def __init__(self):
        self.next_id = 1
        self.spawn_timer = 0
        self.difficulty = 1  # 1-10
        self.wave_count = 0

    def generate_threat(self, canvas_w: int, canvas_h: int, center_x: float, center_y: float) -> AirTarget:
        """Täze howp döretmek."""
        # Tötänleýin görnüş saýlamak (kynlyga görä)
        if self.difficulty <= 3:
            types = ["uav", "helicopter", "fighter_jet"]
            weights = [0.4, 0.3, 0.3]
        elif self.difficulty <= 6:
            types = ["uav", "fighter_jet", "cruise_missile", "bomb"]
            weights = [0.2, 0.3, 0.3, 0.2]
        else:
            types = ["cruise_missile", "ballistic_missile", "fighter_jet", "bomb", "uav"]
            weights = [0.3, 0.2, 0.2, 0.2, 0.1]

        target_type = random.choices(types, weights=weights)[0]
        params = THREAT_TYPES[target_type]

        # Tötänleýin ugur (Aşgabadyň daşyndan)
        angle = random.uniform(0, 2 * math.pi)
        spawn_distance = random.uniform(0.7, 0.95)  # Ekranyň çetinden

        # Spawn pozisiýasy (daşky aýlawda)
        spawn_x = center_x + math.cos(angle) * (canvas_w * 0.45 * spawn_distance)
        spawn_y = center_y + math.sin(angle) * (canvas_h * 0.45 * spawn_distance)

        # Merkeze tarap ugur
        dx = center_x - spawn_x
        dy = center_y - spawn_y
        dist_to_center = math.sqrt(dx*dx + dy*dy)

        # Hereket wektory (merkeze tarap + az manevr)
        heading = math.degrees(math.atan2(dy, dx))
        speed = random.uniform(*params["speed_range"])

        # Normalize ugur wektory
        if dist_to_center > 0:
            vx = (dx / dist_to_center) * (speed / 200)
            vy = (dy / dist_to_center) * (speed / 200)
        else:
            vx, vy = 0, 0

        # Az tötänleýin manevr goşmak
        vx += random.uniform(-0.3, 0.3) * params["maneuver"]
        vy += random.uniform(-0.3, 0.3) * params["maneuver"]

        target = AirTarget(
            id=self.next_id,
            target_type=target_type,
            x=spawn_x,
            y=spawn_y,
            speed=speed,
            altitude=random.uniform(*params["altitude_range"]),
            heading=heading,
            distance=dist_to_center * 300,  # Piksel → metr
            azimuth=math.degrees(angle) % 360,
            rcs=params["rcs"],
            threat_level=params["threat_level"],
            maneuver_factor=params["maneuver"],
            vx=vx,
            vy=vy,
        )

        # Wagt hasaplamasy
        if speed > 0:
            target.time_to_impact = target.distance / speed

        self.next_id += 1
        return target

    def generate_wave(self, canvas_w: int, canvas_h: int, center_x: float, center_y: float, count: int) -> List[AirTarget]:
        """Howp tolkuny döretmek."""
        targets = []
        for _ in range(count):
            targets.append(self.generate_threat(canvas_w, canvas_h, center_x, center_y))
        self.wave_count += 1
        return targets


# ══════════════════════════════════════════════════════════
#  ESASY SIMULÝATOR KLASY
# ══════════════════════════════════════════════════════════

class FK2000SimulatorV3(tk.Frame):
    """
    FK-2000 Howa Goranyş Simulýatory V3.
    Professional derejeli harby simulýator.
    """

    def __init__(self, parent, docs_dir: str, lang: str = "tm"):
        super().__init__(parent, bg="#0a0e14")
        self.docs_dir = docs_dir
        self.lang = lang

        # Saýlanan pozisiýa
        self.selected_position = None  # DEFENSE_POSITIONS key
        self.position_data = None
        self.show_selection = True  # Başda saýlama ekrany

        # Ulgam ýagdaýy
        self.system_state = {
            "power_on": False,
            "combat_mode": False,
            "rlsn_active": False,
            "rlsn_rotating": False,
            "rlso_active": False,
            "oee_active": False,
            "auto_mode": False,
        }

        # Ýarag ýagdaýy
        self.weapons = {
            "missiles_remaining": FK2000_PARAMS["missile_count"],
            "gun_ammo": FK2000_PARAMS["gun_ammo"],
            "missiles_in_flight": [],
        }

        # Nyşanlar we partlamalar
        self.targets: List[AirTarget] = []
        self.missiles: List[Missile] = []
        self.explosions: List[Explosion] = []
        self.selected_target: Optional[AirTarget] = None

        # Generatorlar
        self.air_traffic = AirTrafficGenerator()
        self.threat_assessment = ThreatAssessment()

        # Oýun ýagdaýy
        self.game_active = False
        self.game_paused = False
        self.score = 0
        self.kills = 0
        self.misses = 0
        self.waves_survived = 0
        self.start_time = 0
        self.difficulty = 1
        self.threats_passed = 0  # Geçen (şähere ýeten) howplar
        self.max_threats_passed = 5  # Iň köp geçip biljek howp (soň GAME OVER)

        # Animasiýa
        self.animation_running = False
        self.radar_angle = 0.0
        self.frame_count = 0
        self.last_spawn_time = 0
        self.spawn_interval = 4.0  # Sekuntda bir howp

        # Ekran ölçegleri
        self.canvas_w = 600
        self.canvas_h = 500

        # after() ID-leri (cancel üçin)
        self._game_loop_id = None

        # UI gurmak
        self._setup_ui()

    def destroy(self):
        """Animasiýany duruzyp, widget-i ýok etmek."""
        self.animation_running = False
        self.game_active = False
        if self._game_loop_id is not None:
            self.after_cancel(self._game_loop_id)
            self._game_loop_id = None
        # Klawiatura binding-lerini aýyr
        try:
            root = self.winfo_toplevel()
            for key in ("<p>", "<P>", "<c>", "<C>", "<a>", "<A>",
                         "<g>", "<G>", "<n>", "<N>", "<o>", "<O>",
                         "<f>", "<F>", "<t>", "<T>", "<space>",
                         "<r>", "<R>", "<Tab>", "<1>", "<2>", "<3>", "<4>"):
                root.unbind(key)
        except Exception:
            pass
        super().destroy()

    def _setup_ui(self):
        """Esasy UI gurluşy."""
        # ═══ BAŞLYK ═══
        header = tk.Frame(self, bg="#0d1117", height=50)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(
            header, text="FK-2000 HOWA GORANYS SIMULYATORY",
            font=("Consolas", 16, "bold"), fg="#39ff14", bg="#0d1117"
        ).pack(side=tk.LEFT, padx=20, pady=10)

        # Status indikator
        self.status_label = tk.Label(
            header, text="[ SISTEMA YAPYK ]",
            font=("Consolas", 11), fg="#ff4757", bg="#0d1117"
        )
        self.status_label.pack(side=tk.RIGHT, padx=20)

        # Score
        self.score_label = tk.Label(
            header, text="BAL: 0  |  YOK: 0  |  TOLKUNY: 0",
            font=("Consolas", 10), fg="#ffd700", bg="#0d1117"
        )
        self.score_label.pack(side=tk.RIGHT, padx=20)

        # ═══ ESASY BÖLÜM ═══
        main_frame = tk.Frame(self, bg="#0a0e14")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # SOL PANEL - Dolandyryş
        self._create_control_panel(main_frame)

        # MERKEZ - Taktiki karta + Radar
        center_frame = tk.Frame(main_frame, bg="#0a0e14")
        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        # Taktiki karta (ýokary)
        map_frame = tk.Frame(center_frame, bg="#0d1117")
        map_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 3))

        tk.Label(
            map_frame, text="TAKTIKI KARTA - ASGABAT REGIONY",
            font=("Consolas", 9, "bold"), fg="#39ff14", bg="#0d1117"
        ).pack(pady=2)

        self.map_canvas = tk.Canvas(
            map_frame, bg="#0a0e14",
            highlightthickness=1, highlightbackground="#1a3a1a"
        )
        self.map_canvas.pack(fill=tk.BOTH, expand=True, padx=3, pady=(0, 3))
        self.map_canvas.bind("<Button-1>", self._on_map_click)
        self.map_canvas.bind("<Configure>", self._on_canvas_resize)

        # Radar (aşaky)
        radar_frame = tk.Frame(center_frame, bg="#0d1117", height=200)
        radar_frame.pack(fill=tk.X, pady=(3, 0))
        radar_frame.pack_propagate(False)

        tk.Label(
            radar_frame, text="RADAR GORKEZ",
            font=("Consolas", 9, "bold"), fg="#39ff14", bg="#0d1117"
        ).pack(pady=2)

        self.radar_canvas = tk.Canvas(
            radar_frame, bg="#050a05",
            highlightthickness=1, highlightbackground="#1a3a1a",
            height=170
        )
        self.radar_canvas.pack(fill=tk.BOTH, expand=True, padx=3, pady=(0, 3))

        # SAG PANEL - Maglumat
        self._create_info_panel(main_frame)

        # Başlangyçda pozisiýa saýlama ekranyny görkez
        self.after(100, self._show_position_selection)

    def _create_control_panel(self, parent):
        """Sol dolandyryş paneli."""
        panel = tk.Frame(parent, bg="#0d1117", width=200)
        panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 3))
        panel.pack_propagate(False)

        tk.Label(
            panel, text="DOLANDYRYS",
            font=("Consolas", 10, "bold"), fg="#39ff14", bg="#0d1117"
        ).pack(pady=5)

        # ── ULGAM ──
        self._section_label(panel, "ULGAM")
        self.btn_power = self._cmd_button(panel, "[P] ELEKTRIK", self._toggle_power, "#8b0000")
        self.btn_combat = self._cmd_button(panel, "[C] SOWUS", self._toggle_combat, "#2d4a1a")
        self.btn_auto = self._cmd_button(panel, "[A] AWTO", self._toggle_auto, "#2d4a1a")

        # ── RADAR ──
        self._section_label(panel, "RADAR")
        self.btn_rlsn = self._cmd_button(panel, "[G] RLSN", self._toggle_rlsn, "#2d4a1a")
        self.btn_rlso = self._cmd_button(panel, "[N] RLSO", self._toggle_rlso, "#2d4a1a")
        self.btn_oee = self._cmd_button(panel, "[O] OEE", self._toggle_oee, "#2d4a1a")

        # ── YARAG ──
        self._section_label(panel, "YARAG")
        self.btn_fire_missile = self._cmd_button(panel, "[F] RAKETA UCUR", self._fire_missile, "#8b0000")
        self.btn_fire_gun = self._cmd_button(panel, "[T] OT ATYS", self._fire_gun, "#8b4500")

        # ── OYUN ──
        self._section_label(panel, "SIMULYASIYA")
        self.btn_start = self._cmd_button(panel, ">>> BASLA <<<", self._start_game, "#006400")
        self.btn_pause = self._cmd_button(panel, "[SPACE] PAUZA", self._toggle_pause, "#4a4a00")

        # Ýarag ýagdaýy
        tk.Frame(panel, bg="#1a3a1a", height=1).pack(fill=tk.X, padx=5, pady=5)
        self.ammo_label = tk.Label(
            panel, text="RAKETA: 12/12\nOK: 1400/1400",
            font=("Consolas", 9), fg="#00ff41", bg="#0d1117", justify=tk.LEFT
        )
        self.ammo_label.pack(padx=10, anchor="w")

        # Kynlyk
        self.diff_label = tk.Label(
            panel, text="KYNLYK: 1/10",
            font=("Consolas", 9), fg="#ffd700", bg="#0d1117"
        )
        self.diff_label.pack(padx=10, pady=5, anchor="w")

    def _create_info_panel(self, parent):
        """Sag maglumat paneli."""
        panel = tk.Frame(parent, bg="#0d1117", width=220)
        panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(3, 0))
        panel.pack_propagate(False)

        tk.Label(
            panel, text="HOWP BAHALANDYRMA",
            font=("Consolas", 10, "bold"), fg="#39ff14", bg="#0d1117"
        ).pack(pady=5)

        # C2 Howp sanawy
        self.threat_list_frame = tk.Frame(panel, bg="#0d1117")
        self.threat_list_frame.pack(fill=tk.BOTH, expand=True, padx=5)

        # Saýlanan nyşan maglumaty
        tk.Frame(panel, bg="#1a3a1a", height=1).pack(fill=tk.X, padx=5, pady=3)

        tk.Label(
            panel, text="SAYLANAN NYSAN",
            font=("Consolas", 9, "bold"), fg="#ffd700", bg="#0d1117"
        ).pack(pady=2)

        self.target_info_label = tk.Label(
            panel, text="Nysan saylalmadyk",
            font=("Consolas", 8), fg="#5f6368", bg="#0d1117",
            justify=tk.LEFT, anchor="w"
        )
        self.target_info_label.pack(fill=tk.X, padx=8)

        # Maslahat
        tk.Frame(panel, bg="#1a3a1a", height=1).pack(fill=tk.X, padx=5, pady=3)
        self.advice_label = tk.Label(
            panel, text="",
            font=("Consolas", 8), fg="#17a2b8", bg="#0d1117",
            justify=tk.LEFT, anchor="w", wraplength=200
        )
        self.advice_label.pack(fill=tk.X, padx=8, pady=5)

        # Säheriň gorag ýagdaýy
        tk.Frame(panel, bg="#1a3a1a", height=1).pack(fill=tk.X, padx=5, pady=3)
        tk.Label(
            panel, text="SAHER GORAGY",
            font=("Consolas", 9, "bold"), fg="#ff4757", bg="#0d1117"
        ).pack(pady=2)
        self.city_health_label = tk.Label(
            panel, text="[=====] 5/5",
            font=("Consolas", 10, "bold"), fg="#00ff41", bg="#0d1117"
        )
        self.city_health_label.pack(pady=3)

    def _section_label(self, parent, text):
        """Bölüm başlygy."""
        tk.Frame(parent, bg="#1a3a1a", height=1).pack(fill=tk.X, padx=5, pady=3)
        tk.Label(
            parent, text=f"-- {text} --",
            font=("Consolas", 8), fg="#5e7c3a", bg="#0d1117"
        ).pack()

    def _cmd_button(self, parent, text, command, color):
        """Dolandyryş düwmesi."""
        btn = tk.Label(
            parent, text=text,
            font=("Consolas", 9, "bold"), fg="#e2e4e9",
            bg=color, cursor="hand2", padx=5, pady=4
        )
        btn.pack(fill=tk.X, padx=8, pady=2)
        btn.bind("<Button-1>", lambda e: command())
        btn.bind("<Enter>", lambda e: btn.config(bg=self._lighten(color)))
        btn.bind("<Leave>", lambda e: btn.config(bg=color))
        return btn

    def _lighten(self, color):
        """Reňki ýagtylandyrmak."""
        try:
            r = int(color[1:3], 16)
            g = int(color[3:5], 16)
            b = int(color[5:7], 16)
            r = min(255, r + 30)
            g = min(255, g + 30)
            b = min(255, b + 30)
            return f"#{r:02x}{g:02x}{b:02x}"
        except (ValueError, IndexError):
            return "#3a3a3a"

    # ══════════════════════════════════════════════════════════
    #  DOLANDYRYŞ FUNKSIÝALARY
    # ══════════════════════════════════════════════════════════

    def _toggle_power(self):
        """Elektrik açmak/ýapmak."""
        self.system_state["power_on"] = not self.system_state["power_on"]
        if self.system_state["power_on"]:
            self.status_label.config(text="[ SISTEMA ISLEYA ]", fg="#00ff41")
            self.btn_power.config(bg="#006400")
        else:
            self.status_label.config(text="[ SISTEMA YAPYK ]", fg="#ff4757")
            self.btn_power.config(bg="#8b0000")
            # Ähli ulgamlary öçür
            for key in self.system_state:
                if key != "power_on":
                    self.system_state[key] = False
            self._update_button_states()
        self._draw_all()

    def _toggle_combat(self):
        """Sowuş düzgüni."""
        if not self.system_state["power_on"]:
            return
        self.system_state["combat_mode"] = not self.system_state["combat_mode"]
        if self.system_state["combat_mode"]:
            self.status_label.config(text="[ SOWES DUZGUNI ]", fg="#ff4757")
        else:
            self.status_label.config(text="[ SISTEMA ISLEYA ]", fg="#00ff41")
        self._update_button_states()

    def _toggle_auto(self):
        """Awtomatik düzgün (C2 ulgamy karar berýär)."""
        if not self.system_state["power_on"]:
            return
        self.system_state["auto_mode"] = not self.system_state["auto_mode"]
        self._update_button_states()

    def _toggle_rlsn(self):
        """RLSN (Gözleg radary)."""
        if not self.system_state["power_on"]:
            return
        self.system_state["rlsn_active"] = not self.system_state["rlsn_active"]
        self.system_state["rlsn_rotating"] = self.system_state["rlsn_active"]
        self._update_button_states()

    def _toggle_rlso(self):
        """RLSO (Yzarlaýyş radary)."""
        if not self.system_state["power_on"]:
            return
        self.system_state["rlso_active"] = not self.system_state["rlso_active"]
        self._update_button_states()

    def _toggle_oee(self):
        """OEE (Optiki-elektron enjamy)."""
        if not self.system_state["power_on"]:
            return
        self.system_state["oee_active"] = not self.system_state["oee_active"]
        self._update_button_states()

    def _fire_missile(self):
        """Raketa uçurmak - FK-2000 pozisiýasyndan."""
        if not self._can_fire():
            return
        if not self.selected_target or self.selected_target.destroyed:
            return
        if self.weapons["missiles_remaining"] <= 0:
            return

        target = self.selected_target
        fk_x, fk_y = self._get_fk_position()

        missile = Missile(
            id=len(self.missiles) + 1,
            x=fk_x,
            y=fk_y,
            target_id=target.id,
            target_x=target.x,
            target_y=target.y,
            speed=FK2000_PARAMS["missile_speed"] / 100,
            launch_time=time.time()
        )
        self.missiles.append(missile)
        self.weapons["missiles_remaining"] -= 1
        self._update_ammo_display()

    def _fire_gun(self):
        """Ot atyşy (ýakyn aralyk)."""
        if not self._can_fire():
            return
        if not self.selected_target or self.selected_target.destroyed:
            return
        if self.weapons["gun_ammo"] <= 0:
            return
        if self.selected_target.distance > FK2000_PARAMS["gun_range"]:
            return

        # Ot atyşy - bir seri 100 snarýad (30mm)
        burst = min(100, self.weapons["gun_ammo"])
        self.weapons["gun_ammo"] -= burst
        hit_chance = FK2000_PARAMS["gun_kill_prob"]

        if random.random() < hit_chance:
            self.selected_target.destroyed = True
            self.explosions.append(Explosion(
                x=self.selected_target.x,
                y=self.selected_target.y,
                max_radius=20
            ))
            self.score += 50
            self.kills += 1
        self._update_ammo_display()

    def _can_fire(self) -> bool:
        """Atyş mümkinmi barlamak."""
        return (self.system_state["power_on"] and
                self.system_state["combat_mode"] and
                self.game_active and
                not self.game_paused)

    def _show_position_selection(self):
        """Diwizion/pozisiýa saýlama ekrany."""
        canvas = self.map_canvas
        canvas.delete("all")
        w = canvas.winfo_width() or self.canvas_w
        h = canvas.winfo_height() or self.canvas_h

        # ── Fon: Real Aşgabat topografiýasy ──
        self._draw_ashgabat_terrain(canvas, w, h)

        # ── Başlyk ──
        # Ýarym aýdyň panel
        canvas.create_rectangle(
            w * 0.15, 15, w * 0.85, 55,
            fill="#0a0e14", outline="#39ff14", stipple="gray75"
        )
        canvas.create_text(
            w / 2, 27, text="POZISIYA SAYLANG",
            font=("Consolas", 13, "bold"), fill="#39ff14"
        )
        canvas.create_text(
            w / 2, 44, text="Haýsy diwiziondan Aşgabady gorajak?",
            font=("Consolas", 9), fill="#9ACD32"
        )

        # ── Diwizion pozisiýalaryny kartada görkez ──
        self._position_rects = {}  # Click üçin sakla
        for key, pos in DEFENSE_POSITIONS.items():
            px = w * pos["map_x"]
            py = h * pos["map_y"]

            # Diwizion belgisi (interaktiw)
            rect_id = canvas.create_rectangle(
                px - 35, py - 18, px + 35, py + 18,
                fill="#0d1a0d", outline="#5e7c3a", width=2
            )
            # Ady
            canvas.create_text(
                px, py - 6, text=pos["name"].split(" ")[0],
                font=("Consolas", 8, "bold"), fill="#39ff14"
            )
            # Ulgam
            canvas.create_text(
                px, py + 7, text=pos["system"],
                font=("Consolas", 6), fill="#9ACD32"
            )

            # Jogapkärlik sektory (ýaý)
            sector = pos["sector"]
            canvas.create_arc(
                px - 45, py - 45, px + 45, py + 45,
                start=90 - sector[1], extent=-(360 - (sector[1] - sector[0]) % 360),
                outline="#1a3a1a", width=1, style=tk.ARC, dash=(2, 4)
            )

            self._position_rects[key] = (px - 35, py - 18, px + 35, py + 18)

        # ── Aşgabat şäheri ──
        city_x, city_y = w * 0.50, h * 0.48
        canvas.create_oval(
            city_x - 20, city_y - 15, city_x + 20, city_y + 15,
            fill="#0a1a0a", outline="#2a5a2a", width=2
        )
        canvas.create_text(
            city_x, city_y, text="ASGABAT",
            font=("Consolas", 8, "bold"), fill="#00ff41"
        )

        # ── Maglumat paneli (aşakda) ──
        canvas.create_rectangle(
            10, h - 60, w - 10, h - 5,
            fill="#0a0e14", outline="#1a3a1a"
        )
        canvas.create_text(
            w / 2, h - 45, text="Diwiziony saylamak ucin kartada basyn",
            font=("Consolas", 9), fill="#ffd700"
        )
        canvas.create_text(
            w / 2, h - 25, text="FK-2000 toplumy: Gurtly we 11-nji shaherce diwizionlarynda",
            font=("Consolas", 8), fill="#5e7c3a"
        )

        # Click handler
        canvas.bind("<Button-1>", self._on_position_click)

    def _draw_ashgabat_terrain(self, canvas, w, h):
        """
        Aşgabat regionynyň professional kartasy.
        Stil: gara fon + cyan/teal ýalpyldawuk dizaýn
        (45765 harby bölümiň prezentasiýa stilinde)
        """
        if w < 50 or h < 50:
            canvas.create_rectangle(0, 0, w, h, fill="#080c12")
            return

        # ═══ FON ═══
        # Gradient gara fon (ýokardan aşak garaňkylaşýar)
        for i in range(0, h, 3):
            rel = i / max(1, h)
            r = int(8 + rel * 4)
            g = int(12 + rel * 6)
            b = int(18 + rel * 4)
            color = f"#{max(0,min(255,r)):02x}{max(0,min(255,g)):02x}{max(0,min(255,b)):02x}"
            canvas.create_line(0, i, w, i, fill=color)

        # ═══ GRID (harby karta stili) ═══
        for i in range(0, w, 50):
            canvas.create_line(i, 0, i, h, fill="#0e1520", width=1)
        for i in range(0, h, 50):
            canvas.create_line(0, i, w, i, fill="#0e1520", width=1)
        # Has kiçi grid
        for i in range(0, w, 25):
            canvas.create_line(i, 0, i, h, fill="#0b1018", width=1)
        for i in range(0, h, 25):
            canvas.create_line(0, i, w, i, fill="#0b1018", width=1)

        # ═══ AŞGABAT REGION KONTURY ═══
        # Ahal welaýatynyň çyzgysy (ýönekeýleşdirilen)
        region_points = [
            (0.08, 0.25), (0.15, 0.18), (0.25, 0.12), (0.35, 0.10),
            (0.45, 0.08), (0.55, 0.10), (0.65, 0.12), (0.75, 0.15),
            (0.85, 0.20), (0.92, 0.28),
            (0.95, 0.38), (0.93, 0.48),
            (0.90, 0.55), (0.85, 0.62), (0.78, 0.68),
            (0.70, 0.72), (0.60, 0.75), (0.50, 0.78),
            (0.40, 0.76), (0.30, 0.72), (0.20, 0.68),
            (0.12, 0.60), (0.07, 0.50), (0.05, 0.38),
        ]
        # Daşky ýalpyldawuk çyzyk (glow effekti)
        pts_glow = []
        for rx, ry in region_points:
            pts_glow.extend([int(w * rx), int(h * ry)])
        canvas.create_polygon(
            pts_glow, fill="", outline="#0a2a2a", width=3, smooth=True
        )
        canvas.create_polygon(
            pts_glow, fill="", outline="#0d3d3d", width=1, smooth=True
        )

        # ═══ KÖPETDAG DAGLARY (günorta) ═══
        peaks = [
            (0.02, 0.74), (0.08, 0.70), (0.12, 0.66), (0.16, 0.69),
            (0.20, 0.64), (0.25, 0.67), (0.30, 0.62), (0.35, 0.65),
            (0.40, 0.60), (0.45, 0.63), (0.50, 0.59), (0.55, 0.62),
            (0.60, 0.57), (0.65, 0.60), (0.70, 0.63), (0.75, 0.59),
            (0.80, 0.62), (0.85, 0.65), (0.90, 0.61), (0.95, 0.64),
            (1.0, 0.68),
        ]
        # Dag massiwi
        mt_pts = []
        for rx, ry in peaks:
            mt_pts.extend([int(w * rx), int(h * ry)])
        mt_pts.extend([w, h, 0, h])
        if len(mt_pts) >= 6:
            canvas.create_polygon(mt_pts, fill="#060a10", outline="", smooth=True)

        # Dag çotyrlary - cyan ýalpyldawuk
        for i in range(len(peaks) - 1):
            x1, y1 = int(w * peaks[i][0]), int(h * peaks[i][1])
            x2, y2 = int(w * peaks[i+1][0]), int(h * peaks[i+1][1])
            canvas.create_line(x1, y1, x2, y2, fill="#0a3535", width=2)
            canvas.create_line(x1, y1, x2, y2, fill="#15606a", width=1)

        canvas.create_text(
            w * 0.50, h * 0.82, text="KOPETDAG",
            font=("Consolas", 8, "bold"), fill="#0d4040"
        )

        # ═══ GARAGUM ÇÖLI (demirgazyk) ═══
        canvas.create_text(
            w * 0.50, h * 0.06, text="GARAGUM",
            font=("Consolas", 7), fill="#1a2020"
        )
        # Çöl teksturasy - nokatlar
        random.seed(42)
        for _ in range(30):
            dx = int(w * random.uniform(0.10, 0.90))
            dy = int(h * random.uniform(0.05, 0.30))
            canvas.create_oval(dx, dy, dx + 1, dy + 1, fill="#121820", outline="")
        random.seed()

        # ═══ GARAGUM KANALY ═══
        canal_pts = []
        for i in range(0, w, 15):
            cy_canal = int(h * 0.40 + 4 * math.sin(i / 40))
            canal_pts.extend([i, cy_canal])
        if len(canal_pts) >= 4:
            canvas.create_line(canal_pts, fill="#0a2535", width=2, smooth=True)
            canvas.create_line(canal_pts, fill="#10405a", width=1, smooth=True)

        # ═══ ÝOLLAR ═══
        # Esasy magistral (Aşgabat boyunça gündogar-günbatar)
        road_y = int(h * 0.47)
        canvas.create_line(
            int(w * 0.05), road_y, int(w * 0.95), road_y,
            fill="#152025", width=2, dash=(10, 5)
        )
        # Demirýol
        rail_y = int(h * 0.44)
        canvas.create_line(
            int(w * 0.10), rail_y, int(w * 0.90), rail_y,
            fill="#101820", width=1, dash=(3, 6)
        )

        # ═══ ŞÄHER BINALARY ═══
        random.seed(42)
        for _ in range(60):
            bx = int(w * random.uniform(0.28, 0.72))
            by = int(h * random.uniform(0.36, 0.56))
            size = random.randint(1, 3)
            canvas.create_rectangle(
                bx, by, bx + size, by + size,
                fill="#101822", outline=""
            )
        random.seed()

        # ═══ AŞGABAT ŞÄHERI (merkez) ═══
        city_x, city_y = w * 0.50, h * 0.48
        # Şäher ýalpyldawugy (glow)
        for r in [28, 22, 16]:
            alpha_hex = max(5, 20 - r)
            canvas.create_oval(
                city_x - r, city_y - r, city_x + r, city_y + r,
                outline=f"#{alpha_hex:02x}{alpha_hex+20:02x}{alpha_hex+25:02x}",
                width=1
            )
        canvas.create_text(
            city_x, city_y - 3, text="ASGABAT",
            font=("Consolas", 8, "bold"), fill="#30b0b8"
        )
        canvas.create_text(
            city_x, city_y + 9, text="37.96\u00b0N  58.33\u00b0E",
            font=("Consolas", 5), fill="#1a5560"
        )

        # ═══ AERODROM ═══
        aero_x, aero_y = int(w * 0.78), int(h * 0.48)
        canvas.create_line(
            aero_x - 18, aero_y, aero_x + 18, aero_y,
            fill="#1a4045", width=3
        )
        canvas.create_line(
            aero_x - 7, aero_y - 5, aero_x + 7, aero_y + 5,
            fill="#1a4045", width=2
        )
        canvas.create_text(
            aero_x, aero_y + 12, text="AERO",
            font=("Consolas", 5), fill="#1a5055"
        )

        # ═══ STRATEGIK DESGALAR ═══
        # Suw howdany
        dam_x, dam_y = int(w * 0.22), int(h * 0.58)
        canvas.create_oval(
            dam_x - 6, dam_y - 4, dam_x + 6, dam_y + 4,
            fill="#081520", outline="#0d3040"
        )
        canvas.create_text(dam_x, dam_y + 10, text="SUW", font=("Consolas", 5), fill="#0d3040")

        # Senagat
        ind_x, ind_y = int(w * 0.68), int(h * 0.38)
        canvas.create_rectangle(
            ind_x - 4, ind_y - 3, ind_x + 4, ind_y + 3,
            fill="#101520", outline="#152535"
        )
        canvas.create_text(ind_x, ind_y + 10, text="SEN", font=("Consolas", 5), fill="#152535")

        # ═══ KOMPAS ═══
        # Kompas aýlawy
        comp_x, comp_y = w - 30, 30
        comp_r = 18
        canvas.create_oval(
            comp_x - comp_r, comp_y - comp_r,
            comp_x + comp_r, comp_y + comp_r,
            outline="#1a4550", width=1
        )
        canvas.create_line(
            comp_x, comp_y - comp_r + 2, comp_x, comp_y + comp_r - 2,
            fill="#0d2a30", width=1
        )
        canvas.create_line(
            comp_x - comp_r + 2, comp_y, comp_x + comp_r - 2, comp_y,
            fill="#0d2a30", width=1
        )
        canvas.create_text(comp_x, comp_y - comp_r + 8, text="N", font=("Consolas", 7, "bold"), fill="#30b0b8")
        canvas.create_text(comp_x, comp_y + comp_r - 8, text="S", font=("Consolas", 6), fill="#1a5560")
        canvas.create_text(comp_x - comp_r + 8, comp_y, text="W", font=("Consolas", 6), fill="#1a5560")
        canvas.create_text(comp_x + comp_r - 8, comp_y, text="E", font=("Consolas", 6), fill="#1a5560")
        # Kompas oky
        canvas.create_polygon(
            comp_x, comp_y - 8, comp_x - 3, comp_y, comp_x + 3, comp_y,
            fill="#30b0b8"
        )
        canvas.create_polygon(
            comp_x, comp_y + 8, comp_x - 3, comp_y, comp_x + 3, comp_y,
            fill="#1a4550"
        )

        # ═══ MASŞTAB ═══
        sc_x, sc_y = 15, h - 20
        canvas.create_line(sc_x, sc_y, sc_x + 60, sc_y, fill="#1a5560", width=2)
        canvas.create_line(sc_x, sc_y - 3, sc_x, sc_y + 3, fill="#1a5560", width=1)
        canvas.create_line(sc_x + 60, sc_y - 3, sc_x + 60, sc_y + 3, fill="#1a5560", width=1)
        canvas.create_line(sc_x + 30, sc_y - 2, sc_x + 30, sc_y + 2, fill="#1a5560", width=1)
        canvas.create_text(sc_x + 30, sc_y - 8, text="10 km", font=("Consolas", 6), fill="#1a5560")

        # ═══ ÇARÇYWA ═══
        # Daşky çarçywa (cyan ýalpyldawuk)
        canvas.create_rectangle(
            2, 2, w - 2, h - 2,
            outline="#0d3540", width=1
        )
        # Burç bezegi (suratdaky ýaly)
        corner_len = 20
        for cx_c, cy_c, dx, dy in [
            (4, 4, 1, 1), (w-4, 4, -1, 1),
            (4, h-4, 1, -1), (w-4, h-4, -1, -1)
        ]:
            canvas.create_line(cx_c, cy_c, cx_c + corner_len * dx, cy_c, fill="#20808a", width=2)
            canvas.create_line(cx_c, cy_c, cx_c, cy_c + corner_len * dy, fill="#20808a", width=2)

    def _on_position_click(self, event):
        """Kartada pozisiýa saýlamak."""
        click_x, click_y = event.x, event.y

        for key, (x1, y1, x2, y2) in self._position_rects.items():
            if x1 <= click_x <= x2 and y1 <= click_y <= y2:
                self._select_position(key)
                return

    def _select_position(self, position_key):
        """Pozisiýa saýlandy."""
        self.selected_position = position_key
        self.position_data = DEFENSE_POSITIONS[position_key]
        self.show_selection = False

        # Kartadaky pozisiýany tassykla
        canvas = self.map_canvas
        w = canvas.winfo_width() or self.canvas_w
        h = canvas.winfo_height() or self.canvas_h

        canvas.delete("all")
        self._draw_ashgabat_terrain(canvas, w, h)

        # Saýlanan pozisiýany görkez
        px = w * self.position_data["map_x"]
        py = h * self.position_data["map_y"]

        # Ýaşyl ýanyp-söner effekt
        for r in [50, 40, 30]:
            canvas.create_oval(
                px - r, py - r, px + r, py + r,
                outline="#39ff14", width=1, dash=(3, 3)
            )

        canvas.create_rectangle(
            px - 40, py - 20, px + 40, py + 20,
            fill="#006400", outline="#39ff14", width=3
        )
        canvas.create_text(
            px, py - 5, text=self.position_data["name"].split(" ")[0],
            font=("Consolas", 9, "bold"), fill="#ffffff"
        )
        canvas.create_text(
            px, py + 8, text="SAYLANDI",
            font=("Consolas", 7, "bold"), fill="#ffd700"
        )

        # Tassyklama paneli
        canvas.create_rectangle(
            w * 0.2, h - 80, w * 0.8, h - 10,
            fill="#0a0e14", outline="#39ff14", width=2
        )
        canvas.create_text(
            w / 2, h - 62, text=f"{self.position_data['name']}",
            font=("Consolas", 11, "bold"), fill="#39ff14"
        )
        canvas.create_text(
            w / 2, h - 45, text=f"Ulgam: {self.position_data['system']} | Sektor: {self.position_data['sector'][0]}-{self.position_data['sector'][1]} dereje",
            font=("Consolas", 8), fill="#9ACD32"
        )
        canvas.create_text(
            w / 2, h - 28, text=self.position_data["description"],
            font=("Consolas", 8), fill="#e2e4e9"
        )

        # "BASLA" ýazgysyna click handler
        canvas.create_rectangle(
            w / 2 - 60, h - 18, w / 2 + 60, h - 3,
            fill="#006400", outline="#39ff14"
        )
        canvas.create_text(
            w / 2, h - 10, text=">>> BASLA <<<",
            font=("Consolas", 9, "bold"), fill="#ffd700"
        )

        # Click bilen tassyklamak (awtomatik başlamaýar — ulanyjy özi basmalydyr)
        canvas.bind("<Button-1>", lambda e: self._confirm_position())

    def _confirm_position(self):
        """Pozisiýa tassyklandy, oýuna geç."""
        if self.game_active:
            return
        self.map_canvas.bind("<Button-1>", self._on_map_click)
        self._draw_all()

    def _start_game(self):
        """Simulýasiýany başlatmak."""
        if self.game_active:
            self._reset_game()
            return

        if not self.selected_position:
            self._show_position_selection()
            return

        # Başlangyç maglumat (ilkinji gezek)
        self._show_mission_briefing()

    def _show_mission_briefing(self):
        """Missiýa briefing-ini kartada görkezmek."""
        w = self.map_canvas.winfo_width() or self.canvas_w
        h = self.map_canvas.winfo_height() or self.canvas_h
        cx, cy = w / 2, h / 2

        self.map_canvas.delete("all")

        # Briefing fony
        self.map_canvas.create_rectangle(0, 0, w, h, fill="#0a0e14")

        # Başlyk
        self.map_canvas.create_text(
            cx, 30, text="FK-2000 HOWA GORANYS SIMULYATORY",
            font=("Consolas", 13, "bold"), fill="#39ff14"
        )
        self.map_canvas.create_text(
            cx, 50, text="MISSIYA BRIEFING",
            font=("Consolas", 10), fill="#ffd700"
        )

        # Missiýa maglumatlary
        briefing_lines = [
            "",
            "YAGDAY: Asgabat shaherinin howa girinisine",
            "birnace howp anykladyldy.",
            "",
            "WEZIPE: FK-2000 ulgamyny ulanyp,",
            "shaheri howadan huyjumden goramak.",
            "",
            "DOLANDYRYS:",
            "  [P] Elektrik   [C] Sowus   [A] Awto",
            "  [G] RLSN       [N] RLSO    [O] OEE",
            "  [F] Raketa     [T] Puşka   [Tab] Nysan",
            "  [Space] Pauza  [1-4] Kynlyk",
            "",
            f"  Kynlyk derejesi: {self.difficulty}/10",
            f"  Raketa: {FK2000_PARAMS['missile_count']} sany",
            f"  Snarýad: {FK2000_PARAMS['gun_ammo']} sany",
            "",
            "  >>> BASLA <<< duymesine basyng...",
        ]

        y_offset = 80
        for line in briefing_lines:
            color = "#e2e4e9" if not line.startswith("  [") else "#5e7c3a"
            if "WEZIPE" in line:
                color = "#ff4757"
            elif "DOLANDYRYS" in line:
                color = "#ffd700"
            elif "Kynlyk" in line or "Raketa" in line or "Puşka" in line or "Snarýad" in line:
                color = "#00ff41"
            self.map_canvas.create_text(
                cx, y_offset, text=line,
                font=("Consolas", 9), fill=color
            )
            y_offset += 16

        # Başlamak üçin düwme animasiýasy
        self.map_canvas.create_rectangle(
            cx - 80, y_offset + 5, cx + 80, y_offset + 30,
            fill="#006400", outline="#39ff14"
        )
        self.map_canvas.create_text(
            cx, y_offset + 17, text=">>> MISSIYA BASLA <<<",
            font=("Consolas", 9, "bold"), fill="#39ff14"
        )

        # Click bilen başlatmak
        self.map_canvas.bind("<Button-1>", lambda e: self._begin_mission())

    def _begin_mission(self):
        """Missiýany hakykatdan başlatmak."""
        # Click binding-i aýyr
        self.map_canvas.bind("<Button-1>", self._on_map_click)

        # Ulgamy awtomatik açmak
        self.system_state["power_on"] = True
        self.system_state["combat_mode"] = True
        self.system_state["rlsn_active"] = True
        self.system_state["rlsn_rotating"] = True
        self.system_state["rlso_active"] = True
        self.system_state["oee_active"] = True
        self._update_button_states()
        self.status_label.config(text="[ SOWES DUZGUNI ]", fg="#ff4757")

        self.game_active = True
        self.game_paused = False
        self.score = 0
        self.kills = 0
        self.misses = 0
        self.waves_survived = 0
        self.threats_passed = 0
        self.difficulty = 1
        self.air_traffic.difficulty = 1
        self.start_time = time.time()
        self.last_spawn_time = time.time()
        self.weapons["missiles_remaining"] = FK2000_PARAMS["missile_count"]
        self.weapons["gun_ammo"] = FK2000_PARAMS["gun_ammo"]

        self.btn_start.config(text="[R] TAZEDEN", bg="#8b0000")
        self._update_ammo_display()
        self._start_animation()

        # Ilkinji tolkuny döret
        self._spawn_wave()

    def _reset_game(self):
        """Oýuny täzeden başlatmak."""
        self.game_active = False
        self.animation_running = False
        self.targets.clear()
        self.missiles.clear()
        self.explosions.clear()
        self.selected_target = None
        self.btn_start.config(text=">>> BASLA <<<", bg="#006400")
        self._draw_all()

    def _toggle_pause(self):
        """Pauza."""
        if not self.game_active:
            return
        self.game_paused = not self.game_paused
        if self.game_paused:
            self._pause_start = time.time()
            self.btn_pause.config(text="[SPACE] DOWAM", bg="#006400")
        else:
            # Pauza wagtyny spawn timer-den aýyr (spawn hemen bolmaz)
            if hasattr(self, '_pause_start'):
                pause_duration = time.time() - self._pause_start
                self.last_spawn_time += pause_duration
            self.btn_pause.config(text="[SPACE] PAUZA", bg="#4a4a00")

    # ══════════════════════════════════════════════════════════
    #  OYUN LOOPY
    # ══════════════════════════════════════════════════════════

    def _start_animation(self):
        """Animasiýany başlatmak."""
        self.animation_running = True
        self._game_loop()

    def _game_loop(self):
        """Esasy oýun loopy."""
        if not self.animation_running:
            return

        if not self.game_paused and self.game_active:
            self._update_game_state()
            self.frame_count += 1

        self._draw_all()
        self._game_loop_id = self.after(33, self._game_loop)  # ~30 FPS

    def _update_game_state(self):
        """Oýun ýagdaýyny täzelemek."""
        current_time = time.time()

        # 1. Howp döretmek
        if current_time - self.last_spawn_time > self.spawn_interval:
            self._spawn_threat()
            self.last_spawn_time = current_time

        # 2. Nyşanlary hereket etdirmek
        self._update_targets()

        # 3. Raketalary hereket etdirmek
        self._update_missiles()

        # 4. Partlamalary täzelemek
        self._update_explosions()

        # 5. Radar deteksiýa
        self._update_detection()

        # 6. Awto düzgün (C2)
        if self.system_state["auto_mode"]:
            self._auto_engage()

        # 7. Kynlygy artdyrmak (diňe ýokary — el bilen goýulan derejesini peseltmeýär)
        if self.kills > 0 and self.kills % 5 == 0:
            auto_diff = min(10, 1 + self.kills // 5)
            if auto_diff > self.difficulty:
                self.difficulty = auto_diff
                self.air_traffic.difficulty = auto_diff
                self.spawn_interval = max(1.5, 4.0 - self.difficulty * 0.25)
                try:
                    self.diff_label.config(text=f"KYNLYK: {self.difficulty}/10")
                except tk.TclError:
                    pass

        # 8. Game over barlagy
        if self.threats_passed >= self.max_threats_passed:
            self._game_over()

        # 9. Tolkuny barlagy
        active_targets = [t for t in self.targets if not t.destroyed]
        if len(active_targets) == 0 and current_time - self.last_spawn_time > 2:
            self.waves_survived += 1
            # Täze tolkuny
            if self.waves_survived % 3 == 0:
                # Her 3 tolkundan soň bonus
                self.weapons["missiles_remaining"] = min(
                    FK2000_PARAMS["missile_count"],
                    self.weapons["missiles_remaining"] + 4
                )
                self._update_ammo_display()
            self._spawn_wave()

        # Score täzelemek
        self.score_label.config(
            text=f"BAL: {self.score}  |  YOK: {self.kills}  |  TOLKUNY: {self.waves_survived}"
        )

    def _get_city_center(self):
        """Aşgabat şäheriniň kartadaky merkezi."""
        w = self.map_canvas.winfo_width() or self.canvas_w
        h = self.map_canvas.winfo_height() or self.canvas_h
        return w * 0.50, h * 0.48

    def _get_fk_position(self):
        """FK-2000 pozisiýasy kartada."""
        w = self.map_canvas.winfo_width() or self.canvas_w
        h = self.map_canvas.winfo_height() or self.canvas_h
        if self.position_data:
            return w * self.position_data["map_x"], h * self.position_data["map_y"]
        return w / 2, h * 0.55

    def _spawn_threat(self):
        """Bir howp döretmek - Aşgabat şäherine tarap."""
        w = self.map_canvas.winfo_width() or self.canvas_w
        h = self.map_canvas.winfo_height() or self.canvas_h
        # Howplar şähere (merkeze) tarap gelýär
        city_x, city_y = self._get_city_center()

        target = self.air_traffic.generate_threat(w, h, city_x, city_y)
        self.targets.append(target)

    def _spawn_wave(self):
        """Howp tolkuny döretmek."""
        count = min(2 + self.difficulty, 8)
        w = self.map_canvas.winfo_width() or self.canvas_w
        h = self.map_canvas.winfo_height() or self.canvas_h
        city_x, city_y = self._get_city_center()

        new_targets = self.air_traffic.generate_wave(w, h, city_x, city_y, count)
        self.targets.extend(new_targets)

    def _update_targets(self):
        """Nyşanlary hereket etdirmek."""
        w = self.map_canvas.winfo_width() or self.canvas_w
        h = self.map_canvas.winfo_height() or self.canvas_h
        city_x, city_y = self._get_city_center()
        fk_x, fk_y = self._get_fk_position()

        for target in self.targets:
            if target.destroyed:
                continue

            # Manevr (tötänleýin ugur üýtgemesi)
            if random.random() < target.maneuver_factor * 0.02:
                target.vx += random.uniform(-0.5, 0.5)
                target.vy += random.uniform(-0.5, 0.5)

            # Hereketi ulanmak
            target.x += target.vx
            target.y += target.vy

            # Aralygy FK-2000-den hasapla
            dx = fk_x - target.x
            dy = fk_y - target.y
            target.distance = math.sqrt(dx*dx + dy*dy) * 300

            # Azimut (FK-2000-den)
            target.azimuth = math.degrees(math.atan2(target.x - fk_x, fk_y - target.y)) % 360

            # Şähere ýetdimi?
            dist_to_city = math.sqrt((target.x - city_x)**2 + (target.y - city_y)**2)
            if dist_to_city < 22:
                target.destroyed = True
                self.threats_passed += 1
                self.misses += 1
                self._update_city_health()
                # Partlama (şäherde)
                self.explosions.append(Explosion(
                    x=target.x, y=target.y, max_radius=35
                ))

            # Ekrandan çykdymy (gaçdy)
            if (target.x < -50 or target.x > w + 50 or
                target.y < -50 or target.y > h + 50):
                target.destroyed = True

    def _update_missiles(self):
        """Raketalary hereket etdirmek."""
        for missile in self.missiles:
            if not missile.active:
                continue

            # Nyşany tap
            target = None
            for t in self.targets:
                if t.id == missile.target_id and not t.destroyed:
                    target = t
                    break

            if target is None:
                missile.active = False
                continue

            # Nyşana tarap ugurlana (intercept)
            intercept_x, intercept_y, _ = self.threat_assessment.calculate_intercept_point(
                target, missile.speed * 100
            )

            # Ugur wektory
            dx = intercept_x - missile.x
            dy = intercept_y - missile.y
            dist = math.sqrt(dx*dx + dy*dy)

            if dist < 15:
                # Urgy aralygy!
                missile.active = False
                # Ýok ediş ähtimallygy
                if random.random() < FK2000_PARAMS["missile_kill_prob"]:
                    target.destroyed = True
                    self.score += int(100 * target.threat_level)
                    self.kills += 1
                    self.explosions.append(Explosion(
                        x=target.x, y=target.y, max_radius=25
                    ))
                else:
                    # Sypdyrdy
                    self.explosions.append(Explosion(
                        x=missile.x, y=missile.y, max_radius=15
                    ))
            else:
                # Hereket
                speed = missile.speed
                missile.trail.append((missile.x, missile.y))
                if len(missile.trail) > 20:
                    missile.trail.pop(0)
                missile.x += (dx / dist) * speed
                missile.y += (dy / dist) * speed

    def _update_explosions(self):
        """Partlamalary täzelemek."""
        for exp in self.explosions[:]:
            if exp.expanding:
                exp.radius += 2
                if exp.radius >= exp.max_radius:
                    exp.expanding = False
            else:
                exp.alpha -= 0.05
                if exp.alpha <= 0:
                    self.explosions.remove(exp)

    def _update_detection(self):
        """Radar deteksiýa ulgamy."""
        if not self.system_state["rlsn_active"]:
            return

        for target in self.targets:
            if target.destroyed:
                continue

            # RLSN deteksiýa (aýlanýan radar)
            if self.system_state["rlsn_rotating"]:
                # Radar şöhlesiniň ugurynda bolan nyşanlary tap
                radar_dir = self.radar_angle % 360
                angle_diff = abs(target.azimuth - radar_dir)
                if angle_diff > 180:
                    angle_diff = 360 - angle_diff

                # Radar şöhlesi 6° giňlikde (real FK-2000)
                if angle_diff < 6:
                    # RCS we aralyga görä deteksiýa ähtimallygy
                    detect_prob = min(1.0, target.rcs * 2) * (1 - target.distance / FK2000_PARAMS["detection_range"])
                    if detect_prob > 0.3 or target.detected:
                        target.detected = True

            # RLSO yzarlama
            if self.system_state["rlso_active"] and target.detected:
                if target.distance <= FK2000_PARAMS["tracking_range"]:
                    target.tracked = True

    def _auto_engage(self):
        """Awtomatik hüjüm (C2 karar kabul ediş)."""
        if not self._can_fire():
            return

        # Howp bahalandyrma
        active_targets = [t for t in self.targets if t.detected and not t.destroyed]
        if not active_targets:
            return

        prioritized = self.threat_assessment.prioritize_targets(active_targets)
        if not prioritized:
            return

        # Iň ýokary howpy saýla
        top_threat = prioritized[0]

        # Ýarag maslahatyny al
        weapon = self.threat_assessment.recommend_weapon(top_threat)

        # Eýýäm uçurylýan raketa barmy?
        already_engaged = any(
            m.target_id == top_threat.id and m.active
            for m in self.missiles
        )

        if already_engaged:
            return

        if weapon == "MISSILE" and self.weapons["missiles_remaining"] > 0:
            self.selected_target = top_threat
            self._fire_missile()
        elif weapon == "GUN" and self.weapons["gun_ammo"] > 50:
            self.selected_target = top_threat
            self._fire_gun()

    def _game_over(self):
        """Oýun gutardy — professional netije ekrany."""
        self.game_active = False
        self.animation_running = False
        self.btn_start.config(text="[R] TAZEDEN", bg="#006400")

        w = self.map_canvas.winfo_width() or self.canvas_w
        h = self.map_canvas.winfo_height() or self.canvas_h

        # Statistika hasaplamak
        total_missiles_fired = FK2000_PARAMS["missile_count"] - self.weapons["missiles_remaining"]
        total_gun_fired = FK2000_PARAMS["gun_ammo"] - self.weapons["gun_ammo"]
        accuracy = int(self.kills / max(1, total_missiles_fired + (total_gun_fired // 100)) * 100)
        elapsed = time.time() - self.start_time if self.start_time else 0
        mins = int(elapsed // 60)
        secs = int(elapsed % 60)

        # Fon paneli
        pad = 30
        self.map_canvas.create_rectangle(
            pad, pad, w - pad, h - pad,
            fill="#0a0e14", outline="#9ACD32", width=2
        )

        # Baş ýazgy
        cy = pad + 30
        self.map_canvas.create_text(
            w // 2, cy, text="SIMULYASIYA TAMAMLANDY",
            font=("Consolas", 16, "bold"), fill="#ff4757"
        )
        cy += 35

        # Bal (uly)
        self.map_canvas.create_text(
            w // 2, cy, text=f"BAL: {self.score}",
            font=("Consolas", 28, "bold"), fill="#ffd700"
        )
        cy += 45

        # Statistikalar
        stats = [
            f"Yok edilen:  {self.kills}",
            f"Sypdyrylan:  {self.misses}",
            f"Takyklyk:    {accuracy}%",
            f"Tolkuny:     {self.waves_survived}",
            f"Kynlyk:      {self.difficulty}/10",
            f"Wagt:        {mins:02d}:{secs:02d}",
            f"Raketa:      {total_missiles_fired}/{FK2000_PARAMS['missile_count']} ulanyldy",
            f"Snarýad:     {total_gun_fired}/{FK2000_PARAMS['gun_ammo']} ulanyldy",
        ]
        for stat in stats:
            self.map_canvas.create_text(
                w // 2, cy, text=stat,
                font=("Consolas", 11), fill="#00ff41", anchor="center"
            )
            cy += 22

        cy += 15
        self.map_canvas.create_text(
            w // 2, cy, text="[R] Tazeden baslamak",
            font=("Consolas", 10), fill="#9ACD32"
        )

    # ══════════════════════════════════════════════════════════
    #  ÇYZMAK FUNKSIÝALARY
    # ══════════════════════════════════════════════════════════

    def _draw_all(self):
        """Ähli ekranlary çyzmak."""
        self._draw_tactical_map()
        self._draw_radar()
        self._update_threat_list()

    def _draw_tactical_map(self):
        """Taktiki karta çyzmak - real Aşgabat topografiýasy."""
        canvas = self.map_canvas
        canvas.delete("all")

        w = canvas.winfo_width() or self.canvas_w
        h = canvas.winfo_height() or self.canvas_h
        cx, cy = w / 2, h / 2

        if not self.system_state["power_on"]:
            # Elektrik ýapyk - topografik karta görkez
            self._draw_ashgabat_terrain(canvas, w, h)
            canvas.create_rectangle(
                cx - 100, cy - 20, cx + 100, cy + 20,
                fill="#0a0e14", outline="#ff4757"
            )
            canvas.create_text(
                cx, cy, text="[ ELEKTRIK YAPYK ]",
                font=("Consolas", 12, "bold"), fill="#ff4757"
            )
            return

        # ── Real topografiýa fony ──
        self._draw_ashgabat_terrain(canvas, w, h)

        # ── FK-2000 pozisiýasy (saýlanan diwizion) ──
        if self.position_data:
            fk_x = w * self.position_data["map_x"]
            fk_y = h * self.position_data["map_y"]
        else:
            fk_x, fk_y = cx, h * 0.55

        # ── Gorag aýlawlary (FK-2000 merkezinden) ──
        # Deteksiýa aralygy (45 km)
        det_radius = min(w, h) * 0.43
        canvas.create_oval(
            fk_x - det_radius, fk_y - det_radius,
            fk_x + det_radius, fk_y + det_radius,
            outline="#1a2e1a", width=1, dash=(3, 8)
        )

        # Raketa aralygy (25 km)
        mis_radius = det_radius * (25000 / 45000)
        canvas.create_oval(
            fk_x - mis_radius, fk_y - mis_radius,
            fk_x + mis_radius, fk_y + mis_radius,
            outline="#2a5a2a", width=1, dash=(5, 3)
        )

        # Puşka aralygy (1.5 km)
        gun_radius = det_radius * (1500 / 45000)
        canvas.create_oval(
            fk_x - gun_radius, fk_y - gun_radius,
            fk_x + gun_radius, fk_y + gun_radius,
            outline="#5a2a2a", width=1
        )

        # ── Jogapkärlik sektory (saýlanan diwizion) ──
        if self.position_data:
            sector = self.position_data["sector"]
            canvas.create_arc(
                fk_x - mis_radius, fk_y - mis_radius,
                fk_x + mis_radius, fk_y + mis_radius,
                start=90 - sector[1], extent=-(360 - (sector[1] - sector[0]) % 360),
                outline="#39ff14", width=1, style=tk.ARC, dash=(4, 2)
            )

        # ── Aşgabat şäheri ──
        city_x, city_y = w * 0.50, h * 0.48
        canvas.create_oval(
            city_x - 22, city_y - 14, city_x + 22, city_y + 14,
            fill="", outline="#39ff14", width=1, dash=(2, 2)
        )
        canvas.create_text(
            city_x, city_y, text="ASGABAT",
            font=("Consolas", 7, "bold"), fill="#39ff14"
        )

        # ── Beýleki diwizionlar ──
        for key, pos in DEFENSE_POSITIONS.items():
            px = w * pos["map_x"]
            py = h * pos["map_y"]

            if key == self.selected_position:
                continue  # Öz pozisiýamyz aýratyn çyzylýar

            # Kiçi belgi
            canvas.create_rectangle(
                px - 4, py - 4, px + 4, py + 4,
                fill="#1a2a1a", outline="#3a5a3a"
            )
            canvas.create_text(
                px, py + 10, text=pos["name"].split(" ")[0][:3],
                font=("Consolas", 5), fill="#2a4a2a"
            )

        # ── FK-2000 (saýlanan pozisiýa - oýunçy) ──
        # Ýanyp-söner effekt
        if self.frame_count % 30 < 15:
            canvas.create_oval(
                fk_x - 8, fk_y - 8, fk_x + 8, fk_y + 8,
                outline="#39ff14", width=2
            )
        canvas.create_polygon(
            fk_x - 6, fk_y + 5,
            fk_x, fk_y - 7,
            fk_x + 6, fk_y + 5,
            fill="#39ff14", outline="#00ff41"
        )
        canvas.create_text(
            fk_x, fk_y + 14, text="FK-2000",
            font=("Consolas", 6, "bold"), fill="#00ff41"
        )

        # ── Aralyk ýazgylary ──
        canvas.create_text(
            fk_x + mis_radius + 3, fk_y,
            text="25km", font=("Consolas", 6), fill="#2a5a2a", anchor="w"
        )
        canvas.create_text(
            fk_x + det_radius + 3, fk_y,
            text="45km", font=("Consolas", 6), fill="#1a2e1a", anchor="w"
        )

        # ── Nyşanlar ──
        for target in self.targets:
            if target.destroyed:
                continue
            if not target.detected and self.system_state["rlsn_active"]:
                continue  # Entek tapylmadyk

            # Reňk (howp derejesine görä)
            if target == self.selected_target:
                color = "#ffffff"
                outline = "#00ffff"
            elif target.tracked:
                color = "#ff4757"
                outline = "#ff6b81"
            elif target.detected:
                color = "#ffa502"
                outline = "#ffd700"
            else:
                continue

            # Nyşan çyzmak
            tx, ty = target.x, target.y
            icon = THREAT_TYPES[target.target_type]["icon"]

            # Nyşan belgisi
            canvas.create_text(
                tx, ty, text=icon,
                font=("Consolas", 10, "bold"), fill=color
            )

            # Tutulgan bolsa - kwadrat çarçywa
            if target.tracked:
                canvas.create_rectangle(
                    tx - 10, ty - 10, tx + 10, ty + 10,
                    outline=outline, width=1
                )

            # Ugur çyzygy
            if target.tracked:
                end_x = tx + target.vx * 15
                end_y = ty + target.vy * 15
                canvas.create_line(
                    tx, ty, end_x, end_y,
                    fill=color, width=1, dash=(2, 2)
                )

        # ── Raketalar ──
        for missile in self.missiles:
            if not missile.active:
                continue

            # Yz
            for i, (tx, ty) in enumerate(missile.trail):
                alpha_factor = i / max(1, len(missile.trail))
                trail_color = f"#{int(57*alpha_factor):02x}{int(255*alpha_factor):02x}{int(20*alpha_factor):02x}"
                canvas.create_oval(
                    tx - 1, ty - 1, tx + 1, ty + 1,
                    fill=trail_color, outline=""
                )

            # Raketa
            canvas.create_oval(
                missile.x - 3, missile.y - 3,
                missile.x + 3, missile.y + 3,
                fill="#00ff41", outline="#39ff14"
            )

        # ── Partlamalar ──
        for exp in self.explosions:
            if exp.alpha <= 0:
                continue
            r = int(exp.radius)
            # Daşky aýlaw
            intensity = int(255 * exp.alpha)
            color = f"#{intensity:02x}{int(intensity*0.3):02x}00"
            canvas.create_oval(
                exp.x - r, exp.y - r,
                exp.x + r, exp.y + r,
                outline=color, width=2
            )
            # Içki
            if r > 5:
                inner_r = r // 2
                canvas.create_oval(
                    exp.x - inner_r, exp.y - inner_r,
                    exp.x + inner_r, exp.y + inner_r,
                    outline=f"#{intensity:02x}{intensity:02x}00", width=1
                )

        # ── Maglumat ýazgylary ──
        # Kompas
        canvas.create_text(cx, 12, text="D", font=("Consolas", 8, "bold"), fill="#5e7c3a")
        canvas.create_text(cx, h - 8, text="G", font=("Consolas", 8, "bold"), fill="#5e7c3a")
        canvas.create_text(12, cy, text="B", font=("Consolas", 8, "bold"), fill="#5e7c3a")
        canvas.create_text(w - 12, cy, text="GD", font=("Consolas", 8, "bold"), fill="#5e7c3a")

        # Aralyk ýazgysy
        canvas.create_text(
            cx + mis_radius + 5, cy,
            text="25km", font=("Consolas", 7), fill="#2a4a2a", anchor="w"
        )

    def _draw_radar(self):
        """Radar ekranyny çyzmak."""
        canvas = self.radar_canvas
        canvas.delete("all")

        w = canvas.winfo_width() or 400
        h = canvas.winfo_height() or 170
        cx, cy = w / 2, h / 2
        radius = min(cx, cy) - 10

        if not self.system_state["rlsn_active"]:
            canvas.create_text(
                cx, cy, text="[ RLSN YAPYK ]",
                font=("Consolas", 12), fill="#5f6368"
            )
            return

        # Radar aýlawlary
        for i in range(1, 4):
            r = radius * i / 3
            canvas.create_oval(
                cx - r, cy - r, cx + r, cy + r,
                outline="#0d2a0d", width=1
            )

        # Haç çyzyklary
        canvas.create_line(cx - radius, cy, cx + radius, cy, fill="#0d2a0d")
        canvas.create_line(cx, cy - radius, cx, cy + radius, fill="#0d2a0d")

        # Radar şöhlesi (aýlanýar)
        if self.system_state["rlsn_rotating"]:
            self.radar_angle = (self.radar_angle + 2) % 360
            angle_rad = math.radians(self.radar_angle)
            end_x = cx + radius * math.sin(angle_rad)
            end_y = cy - radius * math.cos(angle_rad)
            canvas.create_line(cx, cy, end_x, end_y, fill="#39ff14", width=2)

            # Şöhle yzy (solgun)
            for i in range(1, 15):
                trail_angle = math.radians(self.radar_angle - i * 2)
                trail_x = cx + radius * math.sin(trail_angle)
                trail_y = cy - radius * math.cos(trail_angle)
                brightness = max(8, 40 - i * 3)
                trail_color = f"#{brightness//4:02x}{brightness:02x}{brightness//4:02x}"
                try:
                    canvas.create_line(cx, cy, trail_x, trail_y, fill=trail_color, width=1)
                except (tk.TclError, ValueError):
                    pass

        # Nyşanlar radarda
        map_w = self.map_canvas.winfo_width() or self.canvas_w
        map_h = self.map_canvas.winfo_height() or self.canvas_h
        map_cx, map_cy = map_w / 2, map_h / 2

        for target in self.targets:
            if target.destroyed or not target.detected:
                continue

            # Radar koordinatlaryna öwürmek
            rel_x = (target.x - map_cx) / (map_w * 0.45) * radius
            rel_y = (target.y - map_cy) / (map_h * 0.45) * radius

            rx = cx + rel_x
            ry = cy + rel_y

            # Çäk barlagy
            if abs(rx - cx) > radius or abs(ry - cy) > radius:
                continue

            # Reňk
            if target == self.selected_target:
                color = "#00ffff"
                size = 4
            elif target.tracked:
                color = "#ff4757"
                size = 3
            else:
                color = "#ffa502"
                size = 2

            canvas.create_oval(
                rx - size, ry - size, rx + size, ry + size,
                fill=color, outline=color
            )

        # Merkez
        canvas.create_oval(cx - 2, cy - 2, cx + 2, cy + 2, fill="#39ff14")

        # Ugur ýazgylary
        canvas.create_text(cx, 5, text="D", font=("Consolas", 7), fill="#1a3a1a")
        canvas.create_text(cx, h - 5, text="G", font=("Consolas", 7), fill="#1a3a1a")

    def _update_threat_list(self):
        """Howp sanawyny täzelemek (C2 paneli)."""
        # Öňki widgetleri aýyr
        for widget in self.threat_list_frame.winfo_children():
            widget.destroy()

        active_targets = [t for t in self.targets if t.detected and not t.destroyed]
        prioritized = self.threat_assessment.prioritize_targets(active_targets)

        for i, target in enumerate(prioritized[:6]):
            score = self.threat_assessment.calculate_threat_score(target)
            params = THREAT_TYPES[target.target_type]

            # Howp derejesi reňki
            if score > 70:
                color = "#ff4757"
            elif score > 40:
                color = "#ffa502"
            else:
                color = "#ffd700"

            # Saýlanan bolsa
            bg = "#1a2a3a" if target == self.selected_target else "#0d1117"

            frame = tk.Frame(self.threat_list_frame, bg=bg, cursor="hand2")
            frame.pack(fill=tk.X, pady=1)

            # Howp maglumaty
            name = params["name_tm"] if self.lang == "tm" else params["name_ru"]
            weapon_rec = self.threat_assessment.recommend_weapon(target)
            weapon_text = {"MISSILE": "RAKETA", "GUN": "PUŞKA", "WAIT": "GARAS"}.get(weapon_rec, "---")

            info_text = f"{params['icon']} T{target.id:02d} {name[:12]:<12} {score:>5.0f}% {weapon_text}"
            label = tk.Label(
                frame, text=info_text,
                font=("Consolas", 8), fg=color, bg=bg,
                anchor="w", padx=3, pady=1
            )
            label.pack(fill=tk.X)

            # Click handler
            def make_click(t):
                return lambda e: self._select_target(t)
            label.bind("<Button-1>", make_click(target))
            frame.bind("<Button-1>", make_click(target))

        # Saýlanan nyşan maglumaty
        if self.selected_target and not self.selected_target.destroyed:
            t = self.selected_target
            params = THREAT_TYPES[t.target_type]
            name = params["name_tm"] if self.lang == "tm" else params["name_ru"]
            weapon = self.threat_assessment.recommend_weapon(t)
            score = self.threat_assessment.calculate_threat_score(t)

            d_km = t.distance / 1000
            info = (
                f"ID: T{t.id:02d}\n"
                f"Gornusi: {name}\n"
                f"Tizlik: {t.speed:.0f} m/s\n"
                f"Beyiklik: {t.altitude:.0f} m\n"
                f"Aralyk: {d_km:.1f} km\n"
                f"Azimut: {t.azimuth:.0f}\n"
                f"Howp: {score:.0f}%\n"
                f"Yarag: {weapon}"
            )
            self.target_info_label.config(text=info, fg="#e2e4e9")

            # Maslahat
            if weapon == "MISSILE":
                self.advice_label.config(
                    text="MASLAHAT: Raketa bilen urmak. [F] basyng.",
                    fg="#00ff41"
                )
            elif weapon == "GUN":
                self.advice_label.config(
                    text="MASLAHAT: Puşka bilen urmak. Yakyn aralyk! [T] basyng.",
                    fg="#ffa502"
                )
            else:
                self.advice_label.config(
                    text="MASLAHAT: Garashyng. Nysan entek uzakda.",
                    fg="#17a2b8"
                )
        else:
            self.target_info_label.config(text="Nysan saylalmadyk", fg="#5f6368")
            self.advice_label.config(text="Kartada nysan saylamak ucin basyng.", fg="#5f6368")

    def _select_target(self, target: AirTarget):
        """Nyşany saýlamak."""
        self.selected_target = target

    def _on_map_click(self, event):
        """Kartada basyldy - iň ýakyn nyşany saýla."""
        click_x, click_y = event.x, event.y
        min_dist = 30  # Piksel
        closest = None

        for target in self.targets:
            if target.destroyed or not target.detected:
                continue
            dist = math.sqrt((target.x - click_x)**2 + (target.y - click_y)**2)
            if dist < min_dist:
                min_dist = dist
                closest = target

        if closest:
            self.selected_target = closest

    def _on_canvas_resize(self, event):
        """Canvas ölçegi üýtgände."""
        self.canvas_w = event.width
        self.canvas_h = event.height

    def _update_button_states(self):
        """Düwme ýagdaýlaryny täzelemek."""
        states = {
            "power_on": (self.btn_power, "#006400", "#8b0000"),
            "combat_mode": (self.btn_combat, "#006400", "#2d4a1a"),
            "auto_mode": (self.btn_auto, "#006400", "#2d4a1a"),
            "rlsn_active": (self.btn_rlsn, "#006400", "#2d4a1a"),
            "rlso_active": (self.btn_rlso, "#006400", "#2d4a1a"),
            "oee_active": (self.btn_oee, "#006400", "#2d4a1a"),
        }
        for key, (btn, on_color, off_color) in states.items():
            if self.system_state[key]:
                btn.config(bg=on_color)
            else:
                btn.config(bg=off_color)

    def _update_ammo_display(self):
        """Ýarag ýagdaýyny täzelemek."""
        m = self.weapons["missiles_remaining"]
        g = self.weapons["gun_ammo"]
        self.ammo_label.config(
            text=f"RAKETA: {m}/{FK2000_PARAMS['missile_count']}\nOK: {g}/{FK2000_PARAMS['gun_ammo']}"
        )

    def _update_city_health(self):
        """Şäher goragy indikatory."""
        remaining = self.max_threats_passed - self.threats_passed
        bar = "=" * remaining + " " * self.threats_passed
        color = "#00ff41" if remaining > 3 else "#ffa502" if remaining > 1 else "#ff4757"
        self.city_health_label.config(
            text=f"[{bar}] {remaining}/{self.max_threats_passed}",
            fg=color
        )

    # ══════════════════════════════════════════════════════════
    #  KLAWIATURA DOLANDYRYŞY
    # ══════════════════════════════════════════════════════════

    def bind_keys(self, root):
        """Klawiatura düwmelerini baglamak."""
        root.bind("<p>", lambda e: self._toggle_power())
        root.bind("<P>", lambda e: self._toggle_power())
        root.bind("<c>", lambda e: self._toggle_combat())
        root.bind("<C>", lambda e: self._toggle_combat())
        root.bind("<a>", lambda e: self._toggle_auto())
        root.bind("<A>", lambda e: self._toggle_auto())
        root.bind("<g>", lambda e: self._toggle_rlsn())
        root.bind("<G>", lambda e: self._toggle_rlsn())
        root.bind("<n>", lambda e: self._toggle_rlso())
        root.bind("<N>", lambda e: self._toggle_rlso())
        root.bind("<o>", lambda e: self._toggle_oee())
        root.bind("<O>", lambda e: self._toggle_oee())
        root.bind("<f>", lambda e: self._fire_missile())
        root.bind("<F>", lambda e: self._fire_missile())
        root.bind("<t>", lambda e: self._fire_gun())
        root.bind("<T>", lambda e: self._fire_gun())
        root.bind("<space>", lambda e: self._toggle_pause())
        root.bind("<r>", lambda e: self._start_game())
        root.bind("<R>", lambda e: self._start_game())
        # Tab bilen indiki nyşana geçmek
        root.bind("<Tab>", lambda e: self._select_next_target())
        # 1-4 kynlyk saýlamak
        root.bind("<1>", lambda e: self._set_difficulty(1))
        root.bind("<2>", lambda e: self._set_difficulty(3))
        root.bind("<3>", lambda e: self._set_difficulty(5))
        root.bind("<4>", lambda e: self._set_difficulty(8))

    def _select_next_target(self):
        """Indiki nyşany saýlamak (Tab)."""
        active_targets = [t for t in self.targets if t.detected and not t.destroyed]
        if not active_targets:
            return
        prioritized = self.threat_assessment.prioritize_targets(active_targets)
        if not prioritized:
            return

        if self.selected_target in prioritized:
            idx = prioritized.index(self.selected_target)
            next_idx = (idx + 1) % len(prioritized)
            self.selected_target = prioritized[next_idx]
        else:
            self.selected_target = prioritized[0]

    def _set_difficulty(self, level):
        """Kynlyk derejesini el bilen sazlamak."""
        if not self.game_active:
            self.difficulty = level
            self.air_traffic.difficulty = level
            self.spawn_interval = max(1.5, 4.0 - level * 0.25)
            try:
                self.diff_label.config(text=f"KYNLYK: {level}/10")
            except tk.TclError:
                pass
