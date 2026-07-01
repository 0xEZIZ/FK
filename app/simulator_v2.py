"""
FK-2000 Real Kabina Simulýatory V2
===================================
Real FK-2000 kabinasynyň 3 iş ýeri bilen doly simulýator:
1. Söweş işini dolandyryş IÝ (Combat Control)
2. RLS IÝ (Radar Control)
3. OEO IÝ (Optical-Electronic Control)

Real tehniki parametrler:
- RLSN: Gözleg radary (C-band, 0.2-60km, 30 nyşan)
- RLSO: Yzarlaýyş radary (Ku-band, AFAR, 4 nyşan/8 raketa)
- Raketa: 12 sany, 1.2-25km, 15m-12km beýiklik
- Puşka: 30mm, 1400 snarýad, 1.5km aralyk
- OEO: IR kamera 16km, lazer 15km, görünýän şöhle kamerasy
"""

import tkinter as tk
from pathlib import Path
import math
import time
import random
import sys
from app.theme import COLORS, FONTS
from app.scenario_manager import ScenarioManager

# ── Real FK-2000 parametrleri ────────────────────────────────
MISSILE_MAX_RANGE = 25000    # 25 km
MISSILE_MIN_RANGE = 1200     # 1.2 km
MISSILE_MAX_ALT = 12000      # 12 km
MISSILE_MIN_ALT = 15         # 15 m
MISSILE_TOTAL = 12           # 12 raketa
TARGET_MAX_SPEED = 1200      # 1200 m/s
CANNON_RANGE = 1500          # 1.5 km
CANNON_TOTAL = 1400          # 1400 ok
CANNON_BURST = 100           # Her atyşda 100 ok
RADAR_MAX_RANGE = 45000      # RLSN 45 km
RLSO_MAX_RANGE = 25000       # RLSO 25 km
REACTION_TIME_SEC = 4        # 4 sek reaksiýa wagty
ANIMATION_FPS = 50           # ms per frame

# Nyşan görnüşleri we parametrleri
TARGET_TYPES = {
    "raketa":   {"name": "Ganatly raketa",  "speed": (600, 900),  "alt": (50, 8000),   "rcs": 0.1,  "threat": "ýokary"},
    "uçar":     {"name": "Söweş uçary",     "speed": (250, 800),  "alt": (1000, 12000), "rcs": 2.0,  "threat": "ýokary"},
    "wertolet": {"name": "Harby wertolet",   "speed": (50, 250),   "alt": (20, 3000),    "rcs": 3.0,  "threat": "orta"},
    "dron":     {"name": "Dron (UÇGA)",      "speed": (30, 150),   "alt": (50, 5000),    "rcs": 0.01, "threat": "orta"},
    "ballistik":{"name": "Ballistik raketa", "speed": (800, 1200), "alt": (5000, 12000), "rcs": 0.5,  "threat": "ýokary"},
}


def safe_print(text):
    """Windows konsolynda emoji we unicode üçin howpsuz print."""
    try:
        print(text)
    except UnicodeEncodeError:
        safe_text = text.encode('ascii', 'ignore').decode('ascii')
        print(safe_text)


class FK2000SimulatorV2(tk.Frame):
    """FK-2000 Real Kabina Simulýatory V2 - 3 Iş Ýeri."""

    def __init__(self, parent, docs_dir: str, lang: str = "tm"):
        super().__init__(parent, bg=COLORS["bg_primary"])
        self.docs_dir = Path(docs_dir)
        self.lang = lang

        # ── Ulgam ýagdaýy ────────────────────────────────
        self.system_state = {
            "power_on": False,
            "combat_mode": False,
            # RLSN — Gözleg radary
            "rlsn_active": False,
            "rlsn_rotating": False,
            # RLSO — Yzarlaýyş radary
            "rlso_active": False,
            "rlso_tracking": False,
            # OEO — Optoelektron ulgamy
            "oeo_active": False,
            "oeo_ir_mode": False,       # IR kamera
            "oeo_laser_active": False,  # Lazer aralyk ölçeýji
            "oeo_camera_mode": "off",   # "off"/"ir"/"visible"
            # Söweş ýagdaýy
            "target_detected": False,
            "target_locked": False,
            "missile_ready": False,
            "fire_permission": False,
        }

        # ── Ýarag-ok sanawy ──────────────────────────────
        self.missile_count = MISSILE_TOTAL
        self.cannon_ammo = CANNON_TOTAL

        # ── Nyşan maglumatlary (real parametrler) ─────────
        self.target = {
            "exists": False,
            "type": "",              # "raketa", "uçar", "wertolet", "dron", "ballistik"
            "type_name": "",         # "Ganatly raketa" we ş.m.
            "distance": 0,           # metr (aralyk)
            "azimuth": 0,            # dereje 0-360
            "altitude": 0,           # metr (beýiklik)
            "speed": 0,              # m/s (tizlik)
            "heading": 180,          # dereje (ugry — 180=günorta=bize tarap)
            "threat_level": "pes",   # "ýokary"/"orta"/"pes"
        }

        # ── Animasiýa ────────────────────────────────────
        self.radar_angle = 0
        self.animation_running = False
        self.target_detect_timer = 0  # RLSN aýlananda nyşan tapma taýmeri
        self.radar_blips = []         # Radar ekranyndaky blip-ler (fade effekti)

        # ── Ssenariý ulgamy ──────────────────────────────
        self.scenario_manager = None
        self.scenario_mode = False
        self.action_callbacks = []
        self.guidance_frame = None    # Ssenariý maslahat paneli

        # ── Düwme referensleri ────────────────────────────
        self.button_refs = {}

        self._setup_ui()

    def destroy(self):
        """Animasiýany we timer-i duruzyp, widget-i ýok etmek."""
        self.animation_running = False
        if self.scenario_manager:
            try:
                self.scenario_manager._stop_timer()
            except Exception:
                pass
        super().destroy()

    def _setup_ui(self):
        """Esasy UI gurluşy."""
        # ── Başlyk ────────────────────────────────────────
        header = tk.Frame(self, bg=COLORS["bg_secondary"], height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(
            header, text="FK-2000 REAL KABINA SIMULYATORY",
            font=("Consolas", 20, "bold"), fg="#9ACD32", bg=COLORS["bg_secondary"]
        ).pack(side=tk.LEFT, padx=30, pady=15)

        # Ssenariý düwmesi
        scenario_btn = tk.Label(
            header, text="SSENARIÝALAR", font=("Segoe UI", 12, "bold"),
            fg="#FFF", bg="#4A5D23", cursor="hand2", padx=20, pady=8
        )
        scenario_btn.pack(side=tk.RIGHT, padx=(0, 20))
        scenario_btn.bind("<Button-1>", lambda e: self._show_scenarios())
        scenario_btn.bind("<Enter>", lambda e: scenario_btn.config(bg="#5E7C3A"))
        scenario_btn.bind("<Leave>", lambda e: scenario_btn.config(bg="#4A5D23"))

        # Ulgam ýagdaýy (sag tarapda)
        status_frame = tk.Frame(header, bg=COLORS["bg_secondary"])
        status_frame.pack(side=tk.RIGHT, padx=30)

        self.power_indicator = tk.Label(
            status_frame, text="ELEKTRIK YAPYK",
            font=("Consolas", 12, "bold"), fg=COLORS["text_muted"], bg=COLORS["bg_secondary"]
        )
        self.power_indicator.pack()

        # ── Ssenariý maslahat paneli (başda gizli) ───────
        self.guidance_frame = tk.Frame(self, bg="#1A2E0A")
        # pack edilmeýär — diňe ssenariý wagtynda görünýär

        # ── Esasy mazmun — 3 iş ýeri ─────────────────────
        content = tk.Frame(self, bg=COLORS["bg_primary"])
        content.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self._content_frame = content

        # Üst setir - Dolandyryş panelleri
        top_row = tk.Frame(content, bg=COLORS["bg_primary"])
        top_row.pack(fill=tk.X, pady=(0, 10))

        self._create_combat_panel(top_row)
        self._create_radar_panel(top_row)
        self._create_oee_panel(top_row)

        # Aşaky setir - Esasy ekranlar
        bottom_row = tk.Frame(content, bg=COLORS["bg_primary"])
        bottom_row.pack(fill=tk.BOTH, expand=True)

        self._create_tactical_display(bottom_row)
        self._create_radar_display(bottom_row)
        self._create_parameters_display(bottom_row)

    # ══════════════════════════════════════════════════════════
    #  1. SÖWEŞ DOLANDYRYŞ PANELİ
    # ══════════════════════════════════════════════════════════

    def _create_combat_panel(self, parent):
        panel = tk.Frame(parent, bg=COLORS["bg_card"],
                         highlightbackground="#9ACD32", highlightthickness=2)
        panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        tk.Label(panel, text="SÖWEŞ DOLANDYRYŞY", font=("Consolas", 13, "bold"),
                 fg="#9ACD32", bg=COLORS["bg_card"]).pack(pady=10)
        tk.Frame(panel, bg="#9ACD32", height=2).pack(fill=tk.X, padx=10)

        buttons = tk.Frame(panel, bg=COLORS["bg_card"])
        buttons.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        self.button_refs['power'] = self._create_control_button(
            buttons, "ELEKTRIK", self._toggle_power,
            row=0, col=0, color="#8B0000", active_color="#B22222")

        self.button_refs['combat'] = self._create_control_button(
            buttons, "SÖWEŞ DÜZGÜNI", self._toggle_combat_mode,
            row=0, col=1, color="#4A5D23", active_color="#5E7C3A")

        self.button_refs['fire_permission'] = self._create_control_button(
            buttons, "ATYŞ RUGSADY", self._toggle_fire_permission,
            row=1, col=0, color="#4A5D23", active_color="#5E7C3A", colspan=2)

        self.button_refs['fire_missile'] = self._create_control_button(
            buttons, "RAKETA UÇUR", self._fire_missile,
            row=2, col=0, color="#8B0000", active_color="#B22222")

        self.button_refs['fire_cannon'] = self._create_control_button(
            buttons, "OT ATYŞ", self._fire_cannon,
            row=2, col=1, color="#8B0000", active_color="#B22222")

        self._create_control_button(
            buttons, "RESET", self._reset_system,
            row=3, col=0, color="#2C3E50", active_color="#34495E", colspan=2)

    # ══════════════════════════════════════════════════════════
    #  2. RLS DOLANDYRYŞ PANELİ
    # ══════════════════════════════════════════════════════════

    def _create_radar_panel(self, parent):
        panel = tk.Frame(parent, bg=COLORS["bg_card"],
                         highlightbackground="#9ACD32", highlightthickness=2)
        panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        tk.Label(panel, text="RLS DOLANDYRYŞ", font=("Consolas", 13, "bold"),
                 fg="#9ACD32", bg=COLORS["bg_card"]).pack(pady=10)
        tk.Frame(panel, bg="#9ACD32", height=2).pack(fill=tk.X, padx=10)

        buttons = tk.Frame(panel, bg=COLORS["bg_card"])
        buttons.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # RLSN — Gözleg radary
        self.button_refs['rlsn'] = self._create_control_button(
            buttons, "RLSN GÖZLEG", self._toggle_rlsn,
            row=0, col=0, color="#4A5D23", active_color="#5E7C3A")

        self.button_refs['rlsn_rotate'] = self._create_control_button(
            buttons, "RLSN AÝLANMA", self._toggle_rlsn_rotation,
            row=0, col=1, color="#4A5D23", active_color="#5E7C3A")

        # RLSO — Yzarlaýyş radary
        self.button_refs['rlso'] = self._create_control_button(
            buttons, "RLSO YZARLAMA", self._toggle_rlso,
            row=1, col=0, color="#4A5D23", active_color="#5E7C3A")

        self.button_refs['rlso_track'] = self._create_control_button(
            buttons, "RLSO TUTMAK", self._toggle_rlso_tracking,
            row=1, col=1, color="#4A5D23", active_color="#5E7C3A")

        # Test nyşan
        self._create_control_button(
            buttons, "NYŞAN DÖRET", self._create_test_target,
            row=2, col=0, color="#8B7500", active_color="#B8960C", colspan=2)

    # ══════════════════════════════════════════════════════════
    #  3. OEO DOLANDYRYŞ PANELİ
    # ══════════════════════════════════════════════════════════

    def _create_oee_panel(self, parent):
        panel = tk.Frame(parent, bg=COLORS["bg_card"],
                         highlightbackground="#9ACD32", highlightthickness=2)
        panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        tk.Label(panel, text="OEO DOLANDYRYŞ", font=("Consolas", 13, "bold"),
                 fg="#9ACD32", bg=COLORS["bg_card"]).pack(pady=10)
        tk.Frame(panel, bg="#9ACD32", height=2).pack(fill=tk.X, padx=10)

        buttons = tk.Frame(panel, bg=COLORS["bg_card"])
        buttons.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        self.button_refs['oeo'] = self._create_control_button(
            buttons, "OEO AÇYK", self._toggle_oeo,
            row=0, col=0, color="#4A5D23", active_color="#5E7C3A")

        self.button_refs['oeo_ir'] = self._create_control_button(
            buttons, "IR KAMERA", self._toggle_oeo_ir,
            row=0, col=1, color="#4A5D23", active_color="#5E7C3A")

        self.button_refs['oeo_laser'] = self._create_control_button(
            buttons, "LAZER ARALYK", self._toggle_oeo_laser,
            row=1, col=0, color="#4A5D23", active_color="#5E7C3A")

        self.button_refs['oeo_mode'] = self._create_control_button(
            buttons, "GIJE/GÜNDIZ", self._toggle_oeo_mode,
            row=1, col=1, color="#4A5D23", active_color="#5E7C3A")

    # ══════════════════════════════════════════════════════════
    #  EKRANLAR
    # ══════════════════════════════════════════════════════════

    def _create_tactical_display(self, parent):
        frame = tk.Frame(parent, bg=COLORS["bg_card"])
        frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        tk.Label(frame, text="TAKTİKİ KARTA", font=("Consolas", 12, "bold"),
                 fg="#9ACD32", bg=COLORS["bg_card"]).pack(pady=5)

        self.tactical_canvas = tk.Canvas(
            frame, bg="#0a0e1a", highlightthickness=2, highlightbackground="#9ACD32")
        self.tactical_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self._draw_tactical_map()

    def _create_radar_display(self, parent):
        frame = tk.Frame(parent, bg=COLORS["bg_card"])
        frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        tk.Label(frame, text="RLSN RADAR EKRANY", font=("Consolas", 12, "bold"),
                 fg="#9ACD32", bg=COLORS["bg_card"]).pack(pady=5)

        self.radar_canvas = tk.Canvas(
            frame, bg="#0a0e1a", highlightthickness=2, highlightbackground="#9ACD32")
        self.radar_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self._draw_radar_screen()

    def _create_parameters_display(self, parent):
        frame = tk.Frame(parent, bg=COLORS["bg_card"], width=260)
        frame.pack(side=tk.LEFT, fill=tk.Y, padx=5)
        frame.pack_propagate(False)

        tk.Label(frame, text="PARAMETRLER", font=("Consolas", 12, "bold"),
                 fg="#9ACD32", bg=COLORS["bg_card"]).pack(pady=5)
        tk.Frame(frame, bg="#9ACD32", height=2).pack(fill=tk.X, padx=10)

        self.params_frame = tk.Frame(frame, bg=COLORS["bg_card"])
        self.params_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self._update_parameters_display()

    # ══════════════════════════════════════════════════════════
    #  KÖMEKÇI
    # ══════════════════════════════════════════════════════════

    def _create_control_button(self, parent, text, command, row, col,
                               color, active_color=None, colspan=1):
        if active_color is None:
            active_color = color

        btn = tk.Label(parent, text=text, font=("Consolas", 10, "bold"),
                       fg="#FFF", bg=color, cursor="hand2",
                       padx=10, pady=8, relief=tk.RAISED)
        btn.grid(row=row, column=col, columnspan=colspan,
                 padx=3, pady=3, sticky="ew")

        def on_enter(e):
            btn.config(bg=active_color, relief=tk.SUNKEN)
        def on_leave(e):
            btn.config(bg=color, relief=tk.RAISED)

        btn.bind("<Button-1>", lambda e: command())
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

        for i in range(2):
            parent.grid_columnconfigure(i, weight=1)
        return btn

    # ══════════════════════════════════════════════════════════
    #  ULGAM DOLANDYRYŞ — ELEKTRIK / SÖWEŞ
    # ══════════════════════════════════════════════════════════

    def _toggle_power(self):
        self.system_state["power_on"] = not self.system_state["power_on"]
        if self.system_state["power_on"]:
            self.power_indicator.config(text="ELEKTRIK AÇYK", fg="#00FF41")
            self._start_animation()
            self._notify_action("power_on")
            safe_print("[SIM] ELEKTRIK AÇYK")
        else:
            self.power_indicator.config(text="ELEKTRIK YAPYK", fg=COLORS["text_muted"])
            self._stop_animation()
            self._reset_system()
        self._update_all_displays()

    def _toggle_combat_mode(self):
        if not self.system_state["power_on"]:
            safe_print("[!] Elektrik açylmadyk!")
            return
        self.system_state["combat_mode"] = not self.system_state["combat_mode"]
        if self.system_state["combat_mode"]:
            self._notify_action("combat_mode")
            safe_print("[SIM] SÖWEŞ DÜZGÜNI AÇYLDY")
        else:
            self.system_state["fire_permission"] = False
            safe_print("[SIM] Söweş düzgüni ýapyldy")
        self._update_all_displays()

    # ══════════════════════════════════════════════════════════
    #  RLSN — GÖZLEG RADARY (nyşan beriji)
    # ══════════════════════════════════════════════════════════

    def _toggle_rlsn(self):
        if not self.system_state["power_on"]:
            safe_print("[!] Elektrik açylmadyk!")
            return
        self.system_state["rlsn_active"] = not self.system_state["rlsn_active"]
        if self.system_state["rlsn_active"]:
            self._notify_action("rlsn_on")
            safe_print("[SIM] RLSN GÖZLEG RADARY AÇYLDY")
        else:
            self.system_state["rlsn_rotating"] = False
            self.system_state["target_detected"] = False
            safe_print("[SIM] RLSN öçürildi")
        self._update_all_displays()

    def _toggle_rlsn_rotation(self):
        if not self.system_state["rlsn_active"]:
            safe_print("[!] RLSN işe goşulmadyk!")
            return
        self.system_state["rlsn_rotating"] = not self.system_state["rlsn_rotating"]
        if self.system_state["rlsn_rotating"]:
            self._notify_action("rlsn_rotate")
            self.target_detect_timer = 0
            safe_print("[SIM] RLSN AÝLANÝAR — nyşan gözlenýär...")
        else:
            safe_print("[SIM] RLSN aýlanmasy durudyldy")

    # ══════════════════════════════════════════════════════════
    #  RLSO — YZARLAÝYŞ RADARY (anyklanyş)
    # ══════════════════════════════════════════════════════════

    def _toggle_rlso(self):
        if not self.system_state["power_on"]:
            safe_print("[!] Elektrik açylmadyk!")
            return
        self.system_state["rlso_active"] = not self.system_state["rlso_active"]
        if self.system_state["rlso_active"]:
            self._notify_action("rlso_on")
            safe_print("[SIM] RLSO YZARLAÝYŞ RADARY AÇYLDY")
        else:
            self.system_state["rlso_tracking"] = False
            self.system_state["target_locked"] = False
            self.system_state["missile_ready"] = False
            safe_print("[SIM] RLSO öçürildi")
        self._update_all_displays()

    def _toggle_rlso_tracking(self):
        if not self.system_state["rlso_active"]:
            safe_print("[!] RLSO işe goşulmadyk!")
            return
        if not self.target["exists"]:
            safe_print("[!] Nyşan tapylmadyk! (Ilki RLSN bilen gözläň)")
            return
        if not self.system_state["target_detected"]:
            safe_print("[!] Nyşan entek RLSN tarapyndan tapylmadyk!")
            return

        self.system_state["rlso_tracking"] = not self.system_state["rlso_tracking"]
        if self.system_state["rlso_tracking"]:
            self.system_state["target_locked"] = True
            self.system_state["missile_ready"] = True
            self._notify_action("rlso_track")
            self._notify_action("missile_ready")
            safe_print("[SIM] NYŞAN TUTULDY! Raketa taýýar!")
        else:
            self.system_state["target_locked"] = False
            self.system_state["missile_ready"] = False
            self.system_state["fire_permission"] = False
            safe_print("[SIM] Yzarlama durudyldy")
        self._update_all_displays()

    # ══════════════════════════════════════════════════════════
    #  OEO — OPTOELEKTRon ULGAMY
    # ══════════════════════════════════════════════════════════

    def _toggle_oeo(self):
        if not self.system_state["power_on"]:
            safe_print("[!] Elektrik açylmadyk!")
            return
        self.system_state["oeo_active"] = not self.system_state["oeo_active"]
        if self.system_state["oeo_active"]:
            self._notify_action("oeo_on")
            safe_print("[SIM] OEO ULGAMY AÇYLDY")
        else:
            self.system_state["oeo_ir_mode"] = False
            self.system_state["oeo_laser_active"] = False
            self.system_state["oeo_camera_mode"] = "off"
            safe_print("[SIM] OEO öçürildi")
        self._update_all_displays()

    def _toggle_oeo_ir(self):
        if not self.system_state["oeo_active"]:
            safe_print("[!] OEO işe goşulmadyk!")
            return
        self.system_state["oeo_ir_mode"] = not self.system_state["oeo_ir_mode"]
        if self.system_state["oeo_ir_mode"]:
            self.system_state["oeo_camera_mode"] = "ir"
            self._notify_action("oeo_ir")
            safe_print("[SIM] IR KAMERA AÇYLDY (640x512, 16km)")
        else:
            self.system_state["oeo_camera_mode"] = "off"
            safe_print("[SIM] IR kamera öçürildi")
        self._update_all_displays()

    def _toggle_oeo_laser(self):
        if not self.system_state["oeo_active"]:
            safe_print("[!] OEO işe goşulmadyk!")
            return
        self.system_state["oeo_laser_active"] = not self.system_state["oeo_laser_active"]
        if self.system_state["oeo_laser_active"]:
            self._notify_action("oeo_laser")
            if self.target["exists"]:
                d_km = self.target["distance"] / 1000
                safe_print(f"[SIM] LAZER ARALYK: {d_km:.1f} km (takyklyk: 5m)")
                # OEO lazer bilen hem nyşan detect bolýar (RLSN alternatiwasy)
                if not self.system_state["target_detected"]:
                    self.system_state["target_detected"] = True
                    self._notify_action("target_detected")
                    safe_print(f"[SIM] OEO nyşan tapdy: {self.target['type_name']}")
            else:
                safe_print("[SIM] LAZER AÇYK — nyşan ýok")
        else:
            safe_print("[SIM] Lazer öçürildi")
        self._update_all_displays()

    def _toggle_oeo_mode(self):
        if not self.system_state["oeo_active"]:
            safe_print("[!] OEO işe goşulmadyk!")
            return
        modes = ["off", "ir", "visible"]
        cur = self.system_state["oeo_camera_mode"]
        idx = (modes.index(cur) + 1) % len(modes) if cur in modes else 0
        self.system_state["oeo_camera_mode"] = modes[idx]
        self.system_state["oeo_ir_mode"] = (modes[idx] == "ir")
        names = {"off": "ÖÇÜK", "ir": "GIJE (IR)", "visible": "GÜNDIZ (Görünýän)"}
        self._notify_action("oeo_mode")
        safe_print(f"[SIM] OEO düzgüni: {names[modes[idx]]}")
        self._update_all_displays()

    # ══════════════════════════════════════════════════════════
    #  ATYŞ RUGSADY
    # ══════════════════════════════════════════════════════════

    def _toggle_fire_permission(self):
        if not self.system_state["power_on"]:
            safe_print("[!] Elektrik açylmadyk!")
            return
        if not self.system_state["combat_mode"]:
            safe_print("[!] Söweş düzgüni açylmadyk!")
            return
        if not self.system_state["target_locked"]:
            safe_print("[!] Nyşan tutulmadyk! (RLSO -> TUTMAK)")
            return
        if not self.system_state["missile_ready"]:
            safe_print("[!] Raketa taýýar däl!")
            return

        self.system_state["fire_permission"] = not self.system_state["fire_permission"]
        if self.system_state["fire_permission"]:
            self._notify_action("fire_permission")
            safe_print("[SIM] ATYŞ RUGSADY BERILDI!")
        else:
            safe_print("[SIM] Atyş rugsady ýatyryldy")
        self._update_all_displays()

    # ══════════════════════════════════════════════════════════
    #  RAKETA UÇURMAK (1.2-25km, 15m-12km beýiklik)
    # ══════════════════════════════════════════════════════════

    def _fire_missile(self):
        if not self.system_state["fire_permission"]:
            safe_print("[!] Atyş rugsady berilmedik!")
            return
        if self.missile_count <= 0:
            safe_print("[!] RAKETA GUTARDY! (0/12)")
            return

        # Aralyk barlagy
        d = self.target["distance"]
        if d < MISSILE_MIN_RANGE:
            safe_print(f"[!] Nyşan gaty ýakyn! ({d}m < {MISSILE_MIN_RANGE}m) — PUŞKA ulanyň!")
            return
        if d > MISSILE_MAX_RANGE:
            safe_print(f"[!] Nyşan gaty uzak! ({d}m > {MISSILE_MAX_RANGE}m)")
            return

        # Beýiklik barlagy
        alt = self.target["altitude"]
        if alt < MISSILE_MIN_ALT:
            safe_print(f"[!] Nyşan gaty pes! ({alt}m < {MISSILE_MIN_ALT}m)")
            return
        if alt > MISSILE_MAX_ALT:
            safe_print(f"[!] Nyşan gaty ýokary! ({alt}m > {MISSILE_MAX_ALT}m)")
            return

        # UÇUR!
        self.missile_count -= 1
        safe_print(f"[SIM] RAKETA UÇURYLDY! (Galdy: {self.missile_count}/{MISSILE_TOTAL})")
        self._notify_action("fire_missile")
        self._animate_missile_launch()

        # Täze nyşan üçin yzarlamany we rugsady täzeden almaly
        self.system_state["fire_permission"] = False
        if self.missile_count > 0:
            # Nyşan heniz bar bolsa, yzarlama dowam edýär → täzeden rugsat almaly
            self.system_state["missile_ready"] = self.system_state["rlso_tracking"]
        else:
            self.system_state["missile_ready"] = False
        self._update_all_displays()

    # ══════════════════════════════════════════════════════════
    #  OT ATYŞ (30mm, 1.5km, 1400 snarýad)
    # ══════════════════════════════════════════════════════════

    def _fire_cannon(self):
        if not self.system_state["power_on"]:
            safe_print("[!] Elektrik açylmadyk!")
            return
        if not self.system_state["combat_mode"]:
            safe_print("[!] Söweş düzgüni açylmadyk!")
            return
        if not self.system_state["target_locked"]:
            safe_print("[!] Nyşan tutulmadyk!")
            return
        if self.cannon_ammo < CANNON_BURST:
            safe_print(f"[!] SNARÝAD ÝETERLIK DÄL! ({self.cannon_ammo}/{CANNON_TOTAL})")
            return

        d = self.target["distance"]
        if d > CANNON_RANGE:
            safe_print(f"[!] Nyşan puşka aralygynyň daşynda! ({d}m > {CANNON_RANGE}m) — RAKETA ulanyň!")
            return

        self.cannon_ammo -= CANNON_BURST
        safe_print(f"[SIM] OT AÇYLDY! 30mm x {CANNON_BURST} snarýad (Galdy: {self.cannon_ammo}/{CANNON_TOTAL})")
        self._notify_action("fire_cannon")

        # Ýakyn aralykda puşka has netijeli
        if random.random() < 0.7:
            self._destroy_target()
        else:
            safe_print("[SIM] Nyşana degmedi — gaýtadan atyň!")
        self._update_all_displays()

    # ══════════════════════════════════════════════════════════
    #  NYŞAN DÖRETMEK (real parametrler bilen)
    # ══════════════════════════════════════════════════════════

    def _create_test_target(self, close_range=False):
        if not self.system_state["rlsn_active"] and not self.system_state["oeo_active"]:
            safe_print("[!] RLSN ýa-da OEO işe goşulmadyk!")
            return

        # Tötänleýin nyşan görnüşi
        t_type = random.choice(list(TARGET_TYPES.keys()))
        t_info = TARGET_TYPES[t_type]

        spd_lo, spd_hi = t_info["speed"]
        alt_lo, alt_hi = t_info["alt"]

        # Ýakyn aralyk (puşka üçin) ýa-da adaty aralyk
        if close_range:
            distance = random.randint(800, 1400)
            altitude = random.randint(max(alt_lo, 15), min(alt_hi, 1500))
        else:
            distance = random.randint(10000, 35000)
            altitude = random.randint(alt_lo, alt_hi)

        self.target = {
            "exists": True,
            "type": t_type,
            "type_name": t_info["name"],
            "distance": distance,
            "azimuth": random.randint(0, 359),
            "altitude": altitude,
            "speed": random.randint(spd_lo, spd_hi),
            "heading": random.randint(150, 210),  # Bize tarap gelýär
            "threat_level": t_info["threat"],
        }
        self.system_state["target_detected"] = True
        self._notify_action("target_detected")
        d_km = self.target["distance"] / 1000
        safe_print(f"[SIM] NYŞAN TAPYLDY: {t_info['name']} | "
                   f"{d_km:.1f}km | {self.target['altitude']}m | "
                   f"{self.target['speed']}m/s | Az:{self.target['azimuth']}°")
        self._update_all_displays()

    def create_scenario_target(self, speed, altitude, distance, azimuth,
                               target_type="raketa"):
        """Ssenariý üçin nyşan döretmek.

        Nyşan döredilýär emma awtomatik 'detected' bolmaýar.
        RLSN aýlanmasy ýa-da OEO lazeri nyşany tapmalydyr.
        """
        t_info = TARGET_TYPES.get(target_type, TARGET_TYPES["raketa"])
        self.target = {
            "exists": True,
            "type": target_type,
            "type_name": t_info["name"],
            "distance": distance,
            "azimuth": azimuth,
            "altitude": altitude,
            "speed": speed,
            "heading": 180,
            "threat_level": t_info["threat"],
        }
        # target_detected = False — RLSN aýlanmasy ýa-da OEO lazeri tapmalydyr
        self.system_state["target_detected"] = False
        self.target_detect_timer = 0
        d_km = distance / 1000
        safe_print(f"[SIM] Nysan doredildi (entek tapylmadyk): {t_info['name']} | "
                   f"{d_km:.1f}km | {altitude}m | {speed}m/s | Az:{azimuth}")
        self._update_all_displays()

    # ══════════════════════════════════════════════════════════
    #  NYŞAN ÝOK ETMEK / RESET
    # ══════════════════════════════════════════════════════════

    def _destroy_target(self):
        safe_print("[SIM] URGY! NYŞAN ÝOK EDILDI!")
        self.target["exists"] = False
        self.system_state["target_detected"] = False
        self.system_state["target_locked"] = False
        self.system_state["rlso_tracking"] = False

    def _reset_system(self):
        self.system_state = {
            "power_on": self.system_state["power_on"],
            "combat_mode": False,
            "rlsn_active": False, "rlsn_rotating": False,
            "rlso_active": False, "rlso_tracking": False,
            "oeo_active": False, "oeo_ir_mode": False,
            "oeo_laser_active": False, "oeo_camera_mode": "off",
            "target_detected": False, "target_locked": False,
            "missile_ready": False, "fire_permission": False,
        }
        self.target["exists"] = False
        self.missile_count = MISSILE_TOTAL
        self.cannon_ammo = CANNON_TOTAL
        self.radar_blips.clear()
        safe_print("[SIM] Ulgam täzeden başladyldy")
        self._update_all_displays()

    # ══════════════════════════════════════════════════════════
    #  TAKTİKİ KARTA ÇYZMAK (polar koordinat)
    # ══════════════════════════════════════════════════════════

    def _draw_tactical_map(self):
        c = self.tactical_canvas
        c.delete("all")
        w = c.winfo_width() or 400
        h = c.winfo_height() or 300
        cx, cy = w // 2, h // 2

        if not self.system_state["power_on"]:
            c.create_text(cx, cy, text="ELEKTRIK YAPYK",
                          font=("Consolas", 14), fill=COLORS["text_muted"])
            return

        # Aralyk halkalary: 5, 10, 15, 25 km
        max_display_range = 30000  # 30 km
        scale = min(w, h) / 2 / max_display_range * 0.85

        for r_km in [5, 10, 15, 25]:
            r_px = int(r_km * 1000 * scale)
            c.create_oval(cx - r_px, cy - r_px, cx + r_px, cy + r_px,
                          outline="#1a2332", width=1)
            c.create_text(cx + r_px + 2, cy - 4, text=f"{r_km}",
                          font=("Consolas", 7), fill="#2a3542", anchor="w")

        # Azimut çyzyklary (her 30°)
        for deg in range(0, 360, 30):
            rad = math.radians(deg - 90)  # 0°=demirgazyk
            r_px = int(25000 * scale)
            x2 = cx + r_px * math.cos(rad)
            y2 = cy + r_px * math.sin(rad)
            c.create_line(cx, cy, x2, y2, fill="#1a2332", width=1)

        # Ugur ýazgylary (D=Demirgazyk, G=Günorta, GB=Günbatar, GD=Gündogar)
        c.create_text(cx, cy - int(25000 * scale) - 8, text="D",
                       font=("Consolas", 8), fill="#3a4552")
        c.create_text(cx, cy + int(25000 * scale) + 8, text="G",
                       font=("Consolas", 8), fill="#3a4552")
        c.create_text(cx - int(25000 * scale) - 10, cy, text="GB",
                       font=("Consolas", 7), fill="#3a4552")
        c.create_text(cx + int(25000 * scale) + 10, cy, text="GD",
                       font=("Consolas", 7), fill="#3a4552")

        # FK-2000 pozisiýasy (merkez)
        c.create_oval(cx - 8, cy - 8, cx + 8, cy + 8,
                       outline="#9ACD32", width=2, fill="#2d5016")
        c.create_text(cx, cy, text="+", font=("Consolas", 10, "bold"), fill="#9ACD32")

        # Nyşan (polar koordinat: distance + azimuth)
        if self.target["exists"]:
            az_rad = math.radians(self.target["azimuth"] - 90)  # 0°=demirgazyk
            dist_px = int(self.target["distance"] * scale)

            tx = cx + dist_px * math.cos(az_rad)
            ty = cy + dist_px * math.sin(az_rad)

            # Howp reňki
            threat_colors = {"ýokary": "#FF4757", "orta": "#FFA502", "pes": "#2ED573"}
            color = threat_colors.get(self.target["threat_level"], "#FFA502")

            if self.system_state["target_locked"]:
                color = "#FF0000"
                # Tutulgy nyşan — haç nişany
                c.create_line(tx - 12, ty, tx + 12, ty, fill=color, width=2)
                c.create_line(tx, ty - 12, tx, ty + 12, fill=color, width=2)
                c.create_oval(tx - 8, ty - 8, tx + 8, ty + 8,
                               outline=color, width=2)
            else:
                c.create_oval(tx - 6, ty - 6, tx + 6, ty + 6,
                               fill=color, outline=color, width=2)

            # Ugur oky
            h_rad = math.radians(self.target["heading"] - 90)
            arrow_len = 15
            ax = tx + arrow_len * math.cos(h_rad)
            ay = ty + arrow_len * math.sin(h_rad)
            c.create_line(tx, ty, ax, ay, fill=color, width=2, arrow=tk.LAST)

            # Maglumat ýazgysy
            d_km = self.target["distance"] / 1000
            info = f"{self.target['type_name'][:8]} {d_km:.0f}km"
            c.create_text(tx + 15, ty - 10, text=info,
                          font=("Consolas", 8), fill=color, anchor="w")

    # ══════════════════════════════════════════════════════════
    #  RADAR EKRANY (PPI stili)
    # ══════════════════════════════════════════════════════════

    def _draw_radar_screen(self):
        c = self.radar_canvas
        c.delete("all")
        w = c.winfo_width() or 400
        h = c.winfo_height() or 300
        cx, cy = w // 2, h // 2
        max_r = min(w, h) // 2 - 10

        if not self.system_state["power_on"]:
            c.create_text(cx, cy, text="ELEKTRIK YAPYK",
                          font=("Consolas", 14), fill=COLORS["text_muted"])
            return

        if not self.system_state["rlsn_active"]:
            c.create_text(cx, cy, text="RLSN YAPYK",
                          font=("Consolas", 14), fill=COLORS["text_muted"])
            return

        # PPI aralyk halkalary
        for i in range(1, 5):
            r = int(max_r * i / 4)
            c.create_oval(cx - r, cy - r, cx + r, cy + r,
                          outline="#1a3a1a", width=1)

        # Haç çyzyklary
        c.create_line(cx - max_r, cy, cx + max_r, cy, fill="#1a3a1a", width=1)
        c.create_line(cx, cy - max_r, cx, cy + max_r, fill="#1a3a1a", width=1)

        # Aýlanýan sweep çyzyk
        if self.system_state["rlsn_rotating"]:
            angle_rad = math.radians(self.radar_angle - 90)
            x2 = cx + max_r * math.cos(angle_rad)
            y2 = cy + max_r * math.sin(angle_rad)
            c.create_line(cx, cy, x2, y2, fill="#9ACD32", width=2)

            # Sweep glow (öňki 30°)
            for fade in range(1, 8):
                fade_angle = self.radar_angle - fade * 4
                fade_rad = math.radians(fade_angle - 90)
                fx = cx + max_r * math.cos(fade_rad)
                fy = cy + max_r * math.sin(fade_rad)
                alpha = max(0, 80 - fade * 12)
                green = max(0, 0x9A - fade * 18)
                color = f"#{0x00:02x}{green:02x}{0x00:02x}"
                c.create_line(cx, cy, fx, fy, fill=color, width=1)

        # Merkez nokady
        c.create_oval(cx - 3, cy - 3, cx + 3, cy + 3, fill="#9ACD32")

        # Nyşan blip
        if self.target["exists"] and self.system_state["target_detected"]:
            az_rad = math.radians(self.target["azimuth"] - 90)
            dist_ratio = min(self.target["distance"] / RADAR_MAX_RANGE, 1.0)
            r_px = int(max_r * dist_ratio)

            bx = cx + r_px * math.cos(az_rad)
            by = cy + r_px * math.sin(az_rad)

            blip_color = "#FF4757" if self.system_state["target_locked"] else "#FFA502"
            blip_size = 5 if self.system_state["target_locked"] else 4
            c.create_oval(bx - blip_size, by - blip_size,
                          bx + blip_size, by + blip_size,
                          fill=blip_color, outline=blip_color)

            # Aralyk we tizlik teksti
            if self.system_state["target_locked"]:
                d_km = self.target["distance"] / 1000
                c.create_text(bx + 10, by - 8, text=f"{d_km:.0f}km",
                              font=("Consolas", 8), fill=blip_color, anchor="w")

    # ══════════════════════════════════════════════════════════
    #  PARAMETRLER EKRANY (ammo tracker dahil)
    # ══════════════════════════════════════════════════════════

    def _update_parameters_display(self):
        for widget in self.params_frame.winfo_children():
            widget.destroy()

        params = [
            ("ELEKTRIK", "AÇYK" if self.system_state["power_on"] else "YAPYK"),
            ("SÖWEŞ", "AÇYK" if self.system_state["combat_mode"] else "YAPYK"),
            ("RLSN", "AÇYK" if self.system_state["rlsn_active"] else "YAPYK"),
            ("RLSO", "AÇYK" if self.system_state["rlso_active"] else "YAPYK"),
            ("OEO", "AÇYK" if self.system_state["oeo_active"] else "YAPYK"),
            ("", ""),
            # Ýarag-ok sanawy
            ("RAKETA", f"{self.missile_count}/{MISSILE_TOTAL}"),
            ("SNARÝAD", f"{self.cannon_ammo}/{CANNON_TOTAL}"),
            ("", ""),
        ]

        if self.target["exists"]:
            d_km = self.target["distance"] / 1000
            params.extend([
                ("NYŞAN", self.target["type_name"]),
                ("HOWP", self.target["threat_level"].upper()),
                ("ARALYK", f"{d_km:.1f} km"),
                ("BEÝIKLIK", f"{self.target['altitude']} m"),
                ("AZIMUT", f"{self.target['azimuth']}°"),
                ("TIZLIK", f"{self.target['speed']} m/s"),
                ("", ""),
                ("TUTULDY", "HAWA" if self.system_state["target_locked"] else "ÝOK"),
                ("ATYŞ", "RUGSAT" if self.system_state["fire_permission"] else "ÝOK"),
            ])
        else:
            params.append(("NYŞAN", "ÝOK"))

        for label, value in params:
            if not label:
                tk.Frame(self.params_frame, bg=COLORS["border"], height=1).pack(
                    fill=tk.X, pady=3)
                continue

            frame = tk.Frame(self.params_frame, bg=COLORS["bg_card"])
            frame.pack(fill=tk.X, pady=1)

            tk.Label(frame, text=label, font=("Consolas", 9),
                     fg=COLORS["text_secondary"], bg=COLORS["bg_card"],
                     anchor="w").pack(side=tk.LEFT)

            # Reňk logikasy
            if value in ["AÇYK", "HAWA", "RUGSAT"]:
                color = "#00FF41"
            elif value == "YAPYK" or value == "ÝOK":
                color = COLORS["text_muted"]
            elif value == "ÝOKARY":
                color = "#FF4757"
            elif value == "ORTA":
                color = "#FFA502"
            elif "/" in value:
                # Ammo — az galsa gyzyl
                parts = value.split("/")
                try:
                    cur = int(parts[0])
                    total = int(parts[1])
                    color = "#FF4757" if cur == 0 else "#FFA502" if cur < total * 0.3 else "#00FF41"
                except ValueError:
                    color = COLORS["text_primary"]
            else:
                color = COLORS["text_primary"]

            tk.Label(frame, text=value, font=("Consolas", 9, "bold"),
                     fg=color, bg=COLORS["bg_card"],
                     anchor="e").pack(side=tk.RIGHT)

    # ══════════════════════════════════════════════════════════
    #  DISPLAY TÄZELEMEK
    # ══════════════════════════════════════════════════════════

    def _update_all_displays(self):
        self._draw_tactical_map()
        self._draw_radar_screen()
        self._update_parameters_display()
        self._update_button_states()

    def _update_button_states(self):
        button_states = {
            'power': self.system_state["power_on"],
            'combat': self.system_state["combat_mode"],
            'rlsn': self.system_state["rlsn_active"],
            'rlsn_rotate': self.system_state["rlsn_rotating"],
            'rlso': self.system_state["rlso_active"],
            'rlso_track': self.system_state["rlso_tracking"],
            'fire_permission': self.system_state["fire_permission"],
            'oeo': self.system_state["oeo_active"],
            'oeo_ir': self.system_state["oeo_ir_mode"],
            'oeo_laser': self.system_state["oeo_laser_active"],
        }

        for btn_name, is_active in button_states.items():
            if btn_name in self.button_refs:
                btn = self.button_refs[btn_name]
                if is_active:
                    btn.config(bg="#5E7C3A", relief=tk.SUNKEN)
                else:
                    btn.config(bg="#4A5D23", relief=tk.RAISED)

        # Power düwmesi aýratyn reňk
        if 'power' in self.button_refs:
            if self.system_state["power_on"]:
                self.button_refs['power'].config(bg="#B22222", relief=tk.SUNKEN)
            else:
                self.button_refs['power'].config(bg="#8B0000", relief=tk.RAISED)

        # Raketa düwmesi
        if 'fire_missile' in self.button_refs:
            can_fire = (self.system_state["fire_permission"] and
                        self.system_state["missile_ready"] and
                        self.missile_count > 0)
            if can_fire:
                self.button_refs['fire_missile'].config(bg="#FF0000", relief=tk.RAISED)
            else:
                self.button_refs['fire_missile'].config(bg="#8B0000", relief=tk.FLAT)

        # Puşka düwmesi
        if 'fire_cannon' in self.button_refs:
            can_cannon = (self.system_state["combat_mode"] and
                          self.system_state["target_locked"] and
                          self.cannon_ammo > 0)
            if can_cannon:
                self.button_refs['fire_cannon'].config(bg="#FF0000", relief=tk.RAISED)
            else:
                self.button_refs['fire_cannon'].config(bg="#8B0000", relief=tk.FLAT)

    # ══════════════════════════════════════════════════════════
    #  ANİMASİÝA
    # ══════════════════════════════════════════════════════════

    def _start_animation(self):
        self.animation_running = True
        self._animate()

    def _stop_animation(self):
        self.animation_running = False

    def _animate(self):
        if not self.animation_running:
            return
        try:
            self.winfo_exists()
        except tk.TclError:
            return

        # RLSN radar aýlanmasy
        if self.system_state["rlsn_rotating"]:
            self.radar_angle = (self.radar_angle + 2) % 360
            self._draw_radar_screen()

            # Nyşan tapma logikasy — RLSN aýlananda 60 frame (~3 sek) soňra tapýar
            if self.target["exists"] and not self.system_state["target_detected"]:
                self.target_detect_timer += 1
                if self.target_detect_timer >= 60:
                    self.system_state["target_detected"] = True
                    self._notify_action("target_detected")
                    safe_print(f"[SIM] RLSN NYŞAN TAPDY: {self.target['type_name']}")
                    self._update_all_displays()

        # Nyşan hereketi (real fizika)
        if self.target["exists"]:
            # Aralyk azalýar (nyşan bize tarap gelýär)
            speed_per_frame = self.target["speed"] * (ANIMATION_FPS / 1000)
            heading_rad = math.radians(self.target["heading"])
            # heading 180° = günorta = bize tarap
            approach_factor = math.cos(math.radians(self.target["heading"] - 180))
            # Diňe bize tarap gelende aralyk azalýar
            if approach_factor > 0:
                self.target["distance"] -= int(speed_per_frame * approach_factor)
            else:
                # Uzaklaşýar — aralyk artýar
                self.target["distance"] += int(speed_per_frame * abs(approach_factor) * 0.5)

            # Azimut biraz üýtgeýär
            az_drift = math.sin(math.radians(self.target["heading"])) * 0.1
            self.target["azimuth"] = (self.target["azimuth"] + az_drift) % 360

            # Aralyk otrisatel bolmagy mümkin däl
            self.target["distance"] = max(0, self.target["distance"])

            # Nyşan geçip gitdi ýa-da ýetdi
            if self.target["distance"] <= 0:
                self.target["exists"] = False
                self.system_state["target_detected"] = False
                self.system_state["target_locked"] = False
                safe_print("[!] NYŞAN GEÇIP GITDI! Gorag başa barmady!")
                self._update_all_displays()

            self._draw_tactical_map()

        self.after(ANIMATION_FPS, self._animate)

    def _animate_missile_launch(self):
        if not self.target["exists"]:
            return

        w = self.tactical_canvas.winfo_width() or 400
        h = self.tactical_canvas.winfo_height() or 300
        cx, cy = w // 2, h // 2

        # Nyşan pozisiýasy
        scale = min(w, h) / 2 / 30000 * 0.85
        az_rad = math.radians(self.target["azimuth"] - 90)
        dist_px = int(self.target["distance"] * scale)
        target_x = cx + dist_px * math.cos(az_rad)
        target_y = cy + dist_px * math.sin(az_rad)

        steps = 20
        dx = (target_x - cx) / steps
        dy = (target_y - cy) / steps

        def animate_step(step):
            if step >= steps:
                self._show_hit_effect(target_x, target_y)
                self._destroy_target()
                self._update_all_displays()
                return

            mx = cx + dx * step
            my = cy + dy * step

            self._draw_tactical_map()
            self.tactical_canvas.create_oval(
                mx - 4, my - 4, mx + 4, my + 4, fill="#FF4757", outline="#FF4757")
            self.tactical_canvas.create_line(
                mx, my, mx - dx * 2, my - dy * 2, fill="#FFA502", width=2)

            self.after(40, lambda: animate_step(step + 1))

        animate_step(0)

    def _show_hit_effect(self, x, y):
        c = self.tactical_canvas
        for i in range(3):
            r = 15 + i * 12
            c.create_oval(x - r, y - r, x + r, y + r, outline="#FF4757", width=2)
        c.create_text(x, y, text="X", font=("Consolas", 20, "bold"), fill="#FF4757")
        self.after(1500, self._draw_tactical_map)

    # ══════════════════════════════════════════════════════════
    #  SSENARIÝ ULGAMY — Simulýator görünýän galýar
    # ══════════════════════════════════════════════════════════

    def _show_scenarios(self):
        # Eger ssenariý eýýäm bar bolsa — duruzyp, täzeden döredýäris
        if self.scenario_manager is not None:
            try:
                self.scenario_manager._stop_timer()
            except Exception:
                pass
            self.scenario_manager.in_training = False
            self.scenario_manager.destroy()
            self.scenario_manager = None
            self.hide_guidance()

        self.scenario_mode = False
        self.scenario_manager = ScenarioManager(self, self, self.lang)

        # Simulýatory gizlemegiň ýerine, ssenariý saýlama ekranyny
        # üstünde (overlay) görkezýäris — place geometry manager bilen
        self.scenario_manager.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.scenario_manager.lift()
        self.scenario_mode = True

    def _hide_scenarios(self):
        self.scenario_mode = False
        if self.scenario_manager:
            self.scenario_manager.place_forget()
            self.scenario_manager.destroy()
            self.scenario_manager = None

    def show_guidance(self, step_text, actions_text):
        """Ssenariý maslahat panelini simulýatoryň ýokarsynda görkezmek."""
        if self.guidance_frame:
            for w in self.guidance_frame.winfo_children():
                w.destroy()

            # Esasy setir — ädim we hereketler
            row = tk.Frame(self.guidance_frame, bg="#1A2E0A")
            row.pack(fill=tk.X, padx=15, pady=(8, 2))

            tk.Label(row, text=step_text,
                     font=("Consolas", 11, "bold"), fg="#9ACD32",
                     bg="#1A2E0A").pack(side=tk.LEFT)

            # Timer we bal (sag tarap)
            if self.scenario_manager:
                sm = self.scenario_manager
                elapsed = time.time() - sm.start_time if sm.start_time else 0
                remaining = max(0, sm.current_scenario.time_limit - elapsed) if sm.current_scenario else 0
                mins = int(remaining // 60)
                secs = int(remaining % 60)
                timer_color = "#FF4757" if remaining < 30 else "#FFD700" if remaining < 60 else "#00FF41"

                tk.Label(row, text=f"  {mins:02d}:{secs:02d}  |  {sm.score} bal",
                         font=("Consolas", 11, "bold"), fg=timer_color,
                         bg="#1A2E0A").pack(side=tk.RIGHT)

            # Gerek bolan hereketler
            tk.Label(self.guidance_frame, text=f"Hereketler: {actions_text}",
                     font=("Consolas", 10), fg="#FFD700",
                     bg="#1A2E0A").pack(padx=15, pady=(0, 8))

            self.guidance_frame.pack(fill=tk.X, before=self._content_frame)

    def hide_guidance(self):
        """Maslahat panelini gizlemek."""
        if self.guidance_frame:
            self.guidance_frame.pack_forget()

    def _notify_action(self, action):
        if self.scenario_mode and self.scenario_manager:
            self.scenario_manager.on_simulator_action(action)
