"""
FK-2000 Real Kabina Simulýatory V2
===================================
Real FK-2000 kabinasynyň 3 iş ýeri bilen doly simulýator:
1. Söweş işini dolandyryş IÝ (Combat Control)
2. RLS IÝ (Radar Control)
3. OEE IÝ (Optical-Electronic Control)
"""

import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk
import math
import time
import sys
from app.theme import COLORS, FONTS
from app.scenario_manager import ScenarioManager

# Unicode print üçin kömekçi funksiýa
def safe_print(text):
    """Windows konsolynda emoji we unicode üçin howpsuz print."""
    try:
        print(text)
    except UnicodeEncodeError:
        # Emoji we ýörite simwollary aýyr
        safe_text = text.encode('ascii', 'ignore').decode('ascii')
        print(safe_text)

class FK2000SimulatorV2(tk.Frame):
    """FK-2000 Real Kabina Simulýatory - 3 İş Ýeri."""

    def __init__(self, parent, docs_dir: str, lang: str = "tm"):
        super().__init__(parent, bg=COLORS["bg_primary"])
        self.docs_dir = Path(docs_dir)
        self.lang = lang

        # Ulgam ýagdaýy
        self.system_state = {
            "power_on": False,
            "combat_mode": False,
            "grls_active": False,
            "grls_rotating": False,
            "nrls_active": False,
            "nrls_tracking": False,
            "oee_active": False,
            "target_detected": False,
            "target_locked": False,
            "missile_ready": False,
            "fire_permission": False,
        }

        # Nyşan maglumatlary
        self.target = {
            "exists": False,
            "x": 0,
            "y": 0,
            "speed": 0,
            "altitude": 0,
            "distance": 0,
            "azimuth": 0,
        }

        # Animasiýa
        self.radar_angle = 0
        self.animation_running = False

        # Ssenariý ýöredijisi
        self.scenario_manager = None
        self.scenario_mode = False

        # Hereket callback-lary (ssenariý üçin)
        self.action_callbacks = []

        self._setup_ui()

    def _setup_ui(self):
        """Esasy UI gurluşy."""
        # Başlyk
        header = tk.Frame(self, bg=COLORS["bg_secondary"], height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(
            header,
            text="🎮 FK-2000 REAL KABINA SIMULÝATORY",
            font=("Sparon", 32, "bold"),
            fg="#9ACD32",
            bg=COLORS["bg_secondary"]
        ).pack(side=tk.LEFT, padx=30, pady=15)

        # Ssenariý düwmesi
        scenario_btn = tk.Label(
            header,
            text="🎯 SSENARIÝALAR",
            font=("Segoe UI", 12, "bold"),
            fg="#FFF",
            bg="#4A5D23",
            cursor="hand2",
            padx=20,
            pady=8
        )
        scenario_btn.pack(side=tk.RIGHT, padx=(0, 20))
        scenario_btn.bind("<Button-1>", lambda e: self._show_scenarios())
        scenario_btn.bind("<Enter>", lambda e: scenario_btn.config(bg="#5E7C3A"))
        scenario_btn.bind("<Leave>", lambda e: scenario_btn.config(bg="#4A5D23"))

        # Ulgam ýagdaýy (sag tarapda)
        status_frame = tk.Frame(header, bg=COLORS["bg_secondary"])
        status_frame.pack(side=tk.RIGHT, padx=30)

        self.power_indicator = tk.Label(
            status_frame,
            text="⚫ ELEKTRIK ÝAPYK",
            font=("Segoe UI", 12, "bold"),
            fg=COLORS["text_muted"],
            bg=COLORS["bg_secondary"]
        )
        self.power_indicator.pack()

        # Esasy mazmun - 3 iş ýeri
        content = tk.Frame(self, bg=COLORS["bg_primary"])
        content.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Üst setir - Dolandyryş panelleri
        top_row = tk.Frame(content, bg=COLORS["bg_primary"])
        top_row.pack(fill=tk.X, pady=(0, 10))

        # 1. Söweş işini dolandyryş paneli
        self._create_combat_panel(top_row)

        # 2. RLS dolandyryş paneli
        self._create_radar_panel(top_row)

        # 3. OEE dolandyryş paneli
        self._create_oee_panel(top_row)

        # Aşaky setir - Esasy ekranlar
        bottom_row = tk.Frame(content, bg=COLORS["bg_primary"])
        bottom_row.pack(fill=tk.BOTH, expand=True)

        # Sol - Taktiki karta
        self._create_tactical_display(bottom_row)

        # Orta - Radar ekrany
        self._create_radar_display(bottom_row)

        # Sag - Parametrler
        self._create_parameters_display(bottom_row)

    # ══════════════════════════════════════════════════════════
    #  1. SÖWEŞ İŞİNİ DOLANDYRYŞ PANELİ
    # ══════════════════════════════════════════════════════════

    def _create_combat_panel(self, parent):
        """Söweş işini dolandyryş paneli."""
        panel = tk.Frame(parent, bg=COLORS["bg_card"],
                        highlightbackground="#9ACD32", highlightthickness=2)
        panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        # Başlyk
        tk.Label(
            panel,
            text="⚔️ SÖWEŞ İŞİNİ DOLANDYRYŞ",
            font=("Segoe UI", 13, "bold"),
            fg="#9ACD32",
            bg=COLORS["bg_card"]
        ).pack(pady=10)

        tk.Frame(panel, bg="#9ACD32", height=2).pack(fill=tk.X, padx=10)

        # Düwmeler frame
        buttons = tk.Frame(panel, bg=COLORS["bg_card"])
        buttons.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # Elektrik düwmesi - gyzyl (howply)
        self._create_control_button(
            buttons, "🔌 ELEKTRIK",
            lambda: self._toggle_power(),
            row=0, col=0, color="#8B0000", active_color="#B22222"
        )

        # Sowuş düzgüni - harby haki
        self._create_control_button(
            buttons, "⚔️ SOWUŞ AÇYK",
            lambda: self._toggle_combat_mode(),
            row=0, col=1, color="#4A5D23", active_color="#5E7C3A"
        )

        # Atyş rugsady - harby haki
        self.fire_permission_btn = self._create_control_button(
            buttons, "🚀 ATYŞ RUGSADY",
            lambda: self._toggle_fire_permission(),
            row=1, col=0, color="#4A5D23", active_color="#5E7C3A", colspan=2
        )

        # Raketa uçurmak - gyzyl (howply)
        self.fire_btn = self._create_control_button(
            buttons, "🔥 RAKETA UÇUR",
            lambda: self._fire_missile(),
            row=2, col=0, color="#8B0000", active_color="#B22222", colspan=2
        )

        # Täzeden başlatmak - garaňky
        self._create_control_button(
            buttons, "🔄 RESET",
            lambda: self._reset_system(),
            row=3, col=0, color="#2C3E50", active_color="#34495E", colspan=2
        )

    # ══════════════════════════════════════════════════════════
    #  2. RLS DOLANDYRYŞ PANELİ
    # ══════════════════════════════════════════════════════════

    def _create_radar_panel(self, parent):
        """RLS dolandyryş paneli."""
        panel = tk.Frame(parent, bg=COLORS["bg_card"],
                        highlightbackground="#9ACD32", highlightthickness=2)
        panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        # Başlyk
        tk.Label(
            panel,
            text="📡 RLS DOLANDYRYŞ",
            font=("Segoe UI", 13, "bold"),
            fg="#9ACD32",
            bg=COLORS["bg_card"]
        ).pack(pady=10)

        tk.Frame(panel, bg="#9ACD32", height=2).pack(fill=tk.X, padx=10)

        buttons = tk.Frame(panel, bg=COLORS["bg_card"])
        buttons.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # GRLS düwmeleri - harby haki
        self._create_control_button(
            buttons, "📡 GRLS AÇYK",
            lambda: self._toggle_grls(),
            row=0, col=0, color="#4A5D23", active_color="#5E7C3A"
        )

        self._create_control_button(
            buttons, "🔄 AÝLANMAK",
            lambda: self._toggle_grls_rotation(),
            row=0, col=1, color="#4A5D23", active_color="#5E7C3A"
        )

        # NRLS düwmeleri - harby haki
        self._create_control_button(
            buttons, "🎯 NRLS AÇYK",
            lambda: self._toggle_nrls(),
            row=1, col=0, color="#4A5D23", active_color="#5E7C3A"
        )

        self._create_control_button(
            buttons, "🔒 YZARLAMAK",
            lambda: self._toggle_nrls_tracking(),
            row=1, col=1, color="#4A5D23", active_color="#5E7C3A"
        )

        # Nyşan döretmek (test üçin) - sary (test)
        self._create_control_button(
            buttons, "✈️ NYŞAN DÖRET",
            lambda: self._create_test_target(),
            row=2, col=0, color="#8B7500", active_color="#B8960C", colspan=2
        )

    # ══════════════════════════════════════════════════════════
    #  3. OEE DOLANDYRYŞ PANELİ
    # ══════════════════════════════════════════════════════════

    def _create_oee_panel(self, parent):
        """OEE dolandyryş paneli."""
        panel = tk.Frame(parent, bg=COLORS["bg_card"],
                        highlightbackground="#9ACD32", highlightthickness=2)
        panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        # Başlyk
        tk.Label(
            panel,
            text="👁️ OEE DOLANDYRYŞ",
            font=("Segoe UI", 13, "bold"),
            fg="#9ACD32",
            bg=COLORS["bg_card"]
        ).pack(pady=10)

        tk.Frame(panel, bg="#9ACD32", height=2).pack(fill=tk.X, padx=10)

        buttons = tk.Frame(panel, bg=COLORS["bg_card"])
        buttons.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # OEE düwmeleri - ähli harby haki
        self._create_control_button(
            buttons, "👁️ OEE AÇYK",
            lambda: self._toggle_oee(),
            row=0, col=0, color="#4A5D23", active_color="#5E7C3A"
        )

        self._create_control_button(
            buttons, "🔭 FOKUS",
            lambda: safe_print("Fokus sazlamak"),
            row=0, col=1, color="#4A5D23", active_color="#5E7C3A"
        )

        self._create_control_button(
            buttons, "📏 LAZER ARALYK",
            lambda: safe_print("Lazer aralyk ölçemek"),
            row=1, col=0, color="#4A5D23", active_color="#5E7C3A", colspan=2
        )

        self._create_control_button(
            buttons, "🌙 GIJE/GÜNDIZ",
            lambda: safe_print("Gije/Gündiz düzgüni"),
            row=2, col=0, color="#4A5D23", active_color="#5E7C3A", colspan=2
        )

    # ══════════════════════════════════════════════════════════
    #  EKRANLAR
    # ══════════════════════════════════════════════════════════

    def _create_tactical_display(self, parent):
        """Taktiki karta ekrany."""
        frame = tk.Frame(parent, bg=COLORS["bg_card"])
        frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        tk.Label(
            frame,
            text="🗺️ TAKTİKİ KARTA",
            font=("Segoe UI", 12, "bold"),
            fg="#9ACD32",
            bg=COLORS["bg_card"]
        ).pack(pady=5)

        self.tactical_canvas = tk.Canvas(
            frame,
            bg="#0a0e1a",
            highlightthickness=2,
            highlightbackground="#9ACD32"
        )
        self.tactical_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self._draw_tactical_map()

    def _create_radar_display(self, parent):
        """Radar ekrany."""
        frame = tk.Frame(parent, bg=COLORS["bg_card"])
        frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        tk.Label(
            frame,
            text="📡 RADAR EKRANY",
            font=("Segoe UI", 12, "bold"),
            fg="#9ACD32",
            bg=COLORS["bg_card"]
        ).pack(pady=5)

        self.radar_canvas = tk.Canvas(
            frame,
            bg="#0a0e1a",
            highlightthickness=2,
            highlightbackground="#9ACD32"
        )
        self.radar_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self._draw_radar_screen()

    def _create_parameters_display(self, parent):
        """Parametrler ekrany."""
        frame = tk.Frame(parent, bg=COLORS["bg_card"], width=250)
        frame.pack(side=tk.LEFT, fill=tk.Y, padx=5)
        frame.pack_propagate(False)

        tk.Label(
            frame,
            text="📊 PARAMETRLER",
            font=("Segoe UI", 12, "bold"),
            fg="#9ACD32",
            bg=COLORS["bg_card"]
        ).pack(pady=5)

        tk.Frame(frame, bg="#9ACD32", height=2).pack(fill=tk.X, padx=10)

        # Parametrler scroll frame
        self.params_frame = tk.Frame(frame, bg=COLORS["bg_card"])
        self.params_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self._update_parameters_display()

    # ══════════════════════════════════════════════════════════
    #  KÖMEKÇI FUNKSIÝALAR
    # ══════════════════════════════════════════════════════════

    def _create_control_button(self, parent, text, command, row, col, color, active_color=None, colspan=1):
        """Dolandyryş düwmesi döretmek."""
        if active_color is None:
            active_color = color

        btn = tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 10, "bold"),
            fg="#FFF",
            bg=color,
            cursor="hand2",
            padx=10,
            pady=8,
            relief=tk.RAISED
        )
        btn.grid(row=row, column=col, columnspan=colspan,
                padx=3, pady=3, sticky="ew")

        # Hover effekti - harby stilinde
        def on_enter(e):
            btn.config(bg=active_color, relief=tk.SUNKEN)

        def on_leave(e):
            btn.config(bg=color, relief=tk.RAISED)

        btn.bind("<Button-1>", lambda e: command())
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

        # Grid configure
        for i in range(2):
            parent.grid_columnconfigure(i, weight=1)

        return btn

    # ══════════════════════════════════════════════════════════
    #  ULGAM DOLANDYRYŞ FUNKSIÝALARY
    # ══════════════════════════════════════════════════════════

    def _toggle_power(self):
        """Elektrik üpjünçiligini açmak/ýapmak."""
        self.system_state["power_on"] = not self.system_state["power_on"]

        if self.system_state["power_on"]:
            self.power_indicator.config(
                text="🟢 ELEKTRIK AÇYK",
                fg="#00FF41"
            )
            self._start_animation()
            self._notify_action("power_on")
            safe_print("ELEKTRIK ACYK!")
        else:
            self.power_indicator.config(
                text="⚫ ELEKTRIK ÝAPYK",
                fg=COLORS["text_muted"]
            )
            self._stop_animation()
            self._reset_system()

        self._update_all_displays()

    def _toggle_combat_mode(self):
        """Sowuş düzgünini açmak/ýapmak."""
        if not self.system_state["power_on"]:
            safe_print("⚠️ Elektrik üpjünçiligi açylmadyk!")
            return

        self.system_state["combat_mode"] = not self.system_state["combat_mode"]
        if self.system_state["combat_mode"]:
            self._notify_action("combat_mode")
            safe_print("⚔️ SOWUŞ DÜZGÜNI AÇYLDY!")
        else:
            self.system_state["fire_permission"] = False
            safe_print("⚠️ Sowuş düzgüni ýapyldy")
        self._update_all_displays()

    def _toggle_fire_permission(self):
        """Atyş rugsadyny bermek."""
        if not self.system_state["combat_mode"]:
            safe_print("⚠️ Sowuş düzgüni açylmadyk!")
            return

        if not self.system_state["target_locked"]:
            safe_print("⚠️ Nyşan tutulmadyk!")
            return

        self.system_state["fire_permission"] = not self.system_state["fire_permission"]
        if self.system_state["fire_permission"]:
            self._notify_action("fire_permission")
            safe_print("✅ ATYŞ RUGSADY BERILDI!")
        else:
            safe_print("⚠️ Atyş rugsady ýatyryldy")
        self._update_all_displays()

    def _toggle_grls(self):
        """GRLS açmak/ýapmak."""
        if not self.system_state["power_on"]:
            safe_print("⚠️ Elektrik üpjünçiligi açylmadyk!")
            return

        self.system_state["grls_active"] = not self.system_state["grls_active"]
        if self.system_state["grls_active"]:
            self._notify_action("grls_on")
            safe_print("📡 GRLS IŞE GOŞULDY!")
        else:
            self.system_state["grls_rotating"] = False
            safe_print("⚠️ GRLS öçürildi")
        self._update_all_displays()

    def _toggle_grls_rotation(self):
        """GRLS aýlanmasyny başlatmak/duruzmak."""
        if not self.system_state["grls_active"]:
            safe_print("⚠️ GRLS işe goşulmadyk!")
            return

        self.system_state["grls_rotating"] = not self.system_state["grls_rotating"]
        if self.system_state["grls_rotating"]:
            self._notify_action("grls_rotate")
            safe_print("🔄 GRLS AÝLANÝAR - Nyşan gözlenýär...")
        else:
            safe_print("⚠️ GRLS aýlanmasy durudyldy")

    def _toggle_nrls(self):
        """NRLS açmak/ýapmak."""
        if not self.system_state["power_on"]:
            safe_print("⚠️ Elektrik üpjünçiligi açylmadyk!")
            return

        self.system_state["nrls_active"] = not self.system_state["nrls_active"]
        if self.system_state["nrls_active"]:
            self._notify_action("nrls_on")
            safe_print("🎯 NRLS IŞE GOŞULDY!")
        else:
            self.system_state["nrls_tracking"] = False
            self.system_state["target_locked"] = False
            self.system_state["missile_ready"] = False
            safe_print("⚠️ NRLS öçürildi")
        self._update_all_displays()

    def _toggle_nrls_tracking(self):
        """NRLS yzarlamasyny başlatmak."""
        if not self.system_state["nrls_active"]:
            safe_print("⚠️ NRLS işe goşulmadyk!")
            return

        if not self.target["exists"]:
            safe_print("⚠️ Nyşan tapylmadyk!")
            return

        self.system_state["nrls_tracking"] = not self.system_state["nrls_tracking"]
        if self.system_state["nrls_tracking"]:
            self.system_state["target_locked"] = True
            self.system_state["missile_ready"] = True
            self._notify_action("nrls_track")
            self._notify_action("missile_ready")
            safe_print("🎯 NYŞAN TUTULDY! Raketa taýýar!")
        else:
            self.system_state["target_locked"] = False
            self.system_state["missile_ready"] = False
            safe_print("⚠️ Yzarlama durudyldy")
        self._update_all_displays()

    def _toggle_oee(self):
        """OEE açmak/ýapmak."""
        if not self.system_state["power_on"]:
            safe_print("⚠️ Elektrik üpjünçiligi açylmadyk!")
            return

        self.system_state["oee_active"] = not self.system_state["oee_active"]
        if self.system_state["oee_active"]:
            safe_print("👁️ OEE IŞE GOŞULDY!")
        else:
            safe_print("⚠️ OEE öçürildi")
        self._update_all_displays()

    def _create_test_target(self):
        """Test nyşany döretmek."""
        if not self.system_state["grls_active"]:
            safe_print("⚠️ GRLS işe goşulmadyk!")
            return

        # Tötänleýin pozisiýada nyşan döretmek
        import random
        self.target = {
            "exists": True,
            "x": random.randint(200, 600),
            "y": random.randint(50, 150),
            "speed": random.randint(200, 800),  # m/s
            "altitude": random.randint(3000, 10000),  # m
            "distance": random.randint(10000, 30000),  # m
            "azimuth": random.randint(0, 360),  # dereje
            "vx": random.uniform(-2, 2),  # Hereket tizligi X
            "vy": random.uniform(0.5, 2),  # Hereket tizligi Y (aşak)
        }
        self.system_state["target_detected"] = True
        self._notify_action("target_detected")
        safe_print(f"NYSAN TAPYLDY! Aralyk: {self.target['distance']}m, Beýiklik: {self.target['altitude']}m")
        self._update_all_displays()

    def _fire_missile(self):
        """Raketa uçurmak."""
        if not (self.system_state["fire_permission"] and
                self.system_state["missile_ready"] and
                self.system_state["target_locked"]):
            safe_print("⚠️ ATYŞ ŞERTLERI ÝERINE ÝETIRILMEDI!")
            if not self.system_state["fire_permission"]:
                safe_print("   - Atyş rugsady ýok")
            if not self.system_state["missile_ready"]:
                safe_print("   - Raketa taýýar däl")
            if not self.system_state["target_locked"]:
                safe_print("   - Nyşan tutulmadyk")
            return

        safe_print("🚀 RAKETA UÇURYLDY!")
        self._notify_action("fire_missile")

        # Raketa animasiýasy başlatmak
        self._animate_missile_launch()

        # Ulgamy täzeden sazlamak
        self.system_state["missile_ready"] = False
        self.system_state["fire_permission"] = False
        self._update_all_displays()

    def _reset_system(self):
        """Ulgamy täzeden başlatmak."""
        self.system_state = {
            "power_on": self.system_state["power_on"],
            "combat_mode": False,
            "grls_active": False,
            "grls_rotating": False,
            "nrls_active": False,
            "nrls_tracking": False,
            "oee_active": False,
            "target_detected": False,
            "target_locked": False,
            "missile_ready": False,
            "fire_permission": False,
        }
        self.target["exists"] = False
        self._update_all_displays()

    # ══════════════════════════════════════════════════════════
    #  ÇYZMAK FUNKSIÝALARY
    # ══════════════════════════════════════════════════════════

    def _draw_tactical_map(self):
        """Taktiki karta çyzmak."""
        self.tactical_canvas.delete("all")
        w = self.tactical_canvas.winfo_width() or 400
        h = self.tactical_canvas.winfo_height() or 300

        if not self.system_state["power_on"]:
            self.tactical_canvas.create_text(
                w//2, h//2,
                text="⚡ ELEKTRIK ÝAPYK",
                font=("Segoe UI", 16),
                fill=COLORS["text_muted"]
            )
            return

        # Grid
        for i in range(0, w, 50):
            self.tactical_canvas.create_line(
                i, 0, i, h,
                fill="#1a2332", width=1
            )
        for i in range(0, h, 50):
            self.tactical_canvas.create_line(
                0, i, w, i,
                fill="#1a2332", width=1
            )

        # FK-2000 pozisiýasy (merkez)
        cx, cy = w//2, h - 50
        self.tactical_canvas.create_oval(
            cx-15, cy-15, cx+15, cy+15,
            outline="#9ACD32", width=3, fill="#2d5016"
        )
        self.tactical_canvas.create_text(
            cx, cy,
            text="🚀",
            font=("Segoe UI", 16)
        )

        # Nyşan
        if self.target["exists"]:
            tx, ty = self.target["x"], self.target["y"]
            color = "#FF4757" if self.system_state["target_locked"] else "#FFA502"
            self.tactical_canvas.create_oval(
                tx-10, ty-10, tx+10, ty+10,
                outline=color, width=2, fill=color
            )
            self.tactical_canvas.create_text(
                tx, ty,
                text="✈️",
                font=("Segoe UI", 12)
            )

    def _draw_radar_screen(self):
        """Radar ekrany çyzmak."""
        self.radar_canvas.delete("all")
        w = self.radar_canvas.winfo_width() or 400
        h = self.radar_canvas.winfo_height() or 300
        cx, cy = w//2, h//2

        if not self.system_state["power_on"]:
            self.radar_canvas.create_text(
                cx, cy,
                text="⚡ ELEKTRIK ÝAPYK",
                font=("Segoe UI", 16),
                fill=COLORS["text_muted"]
            )
            return

        if not self.system_state["grls_active"]:
            self.radar_canvas.create_text(
                cx, cy,
                text="📡 GRLS ÝAPYK",
                font=("Segoe UI", 16),
                fill=COLORS["text_muted"]
            )
            return

        # Radar çeňňekleri
        for r in [50, 100, 150]:
            self.radar_canvas.create_oval(
                cx-r, cy-r, cx+r, cy+r,
                outline="#2d5016", width=1
            )

        # Radar çyzygy (aýlanýar)
        if self.system_state["grls_rotating"]:
            angle_rad = math.radians(self.radar_angle)
            x2 = cx + 150 * math.cos(angle_rad)
            y2 = cy + 150 * math.sin(angle_rad)
            self.radar_canvas.create_line(
                cx, cy, x2, y2,
                fill="#9ACD32", width=2
            )

        # Merkez
        self.radar_canvas.create_oval(
            cx-5, cy-5, cx+5, cy+5,
            fill="#9ACD32"
        )

        # Nyşan
        if self.target["exists"]:
            # Radar koordinatlaryna öwürmek
            tx = cx + (self.target["x"] - w//2) * 0.3
            ty = cy + (self.target["y"] - h//2) * 0.3
            color = "#FF4757" if self.system_state["target_locked"] else "#FFA502"
            self.radar_canvas.create_oval(
                tx-5, ty-5, tx+5, ty+5,
                fill=color, outline=color, width=2
            )

    def _update_parameters_display(self):
        """Parametrler ekranyny täzelemek."""
        for widget in self.params_frame.winfo_children():
            widget.destroy()

        params = [
            ("🔌 Elektrik", "AÇYK" if self.system_state["power_on"] else "ÝAPYK"),
            ("⚔️ Sowuş", "AÇYK" if self.system_state["combat_mode"] else "ÝAPYK"),
            ("📡 GRLS", "AÇYK" if self.system_state["grls_active"] else "ÝAPYK"),
            ("🎯 NRLS", "AÇYK" if self.system_state["nrls_active"] else "ÝAPYK"),
            ("👁️ OEE", "AÇYK" if self.system_state["oee_active"] else "ÝAPYK"),
            ("", ""),
            ("✈️ Nyşan", "BAR" if self.target["exists"] else "ÝOK"),
            ("🔒 Tutuldy", "HAWA" if self.system_state["target_locked"] else "ÝOK"),
            ("🚀 Raketa", "TAÝÝAR" if self.system_state["missile_ready"] else "ÝOK"),
            ("🔥 Atyş", "RUGSAT" if self.system_state["fire_permission"] else "ÝOK"),
        ]

        if self.target["exists"]:
            params.extend([
                ("", ""),
                ("📏 Aralyk", f"{self.target['distance']} m"),
                ("⬆️ Beýiklik", f"{self.target['altitude']} m"),
                ("🧭 Azimut", f"{self.target['azimuth']}°"),
                ("⚡ Tizlik", f"{self.target['speed']} m/s"),
            ])

        for label, value in params:
            if not label:
                tk.Frame(self.params_frame, bg=COLORS["border"], height=1).pack(
                    fill=tk.X, pady=5
                )
                continue

            frame = tk.Frame(self.params_frame, bg=COLORS["bg_card"])
            frame.pack(fill=tk.X, pady=2)

            tk.Label(
                frame,
                text=label,
                font=("Segoe UI", 10),
                fg=COLORS["text_secondary"],
                bg=COLORS["bg_card"],
                anchor="w"
            ).pack(side=tk.LEFT)

            color = "#00FF41" if value in ["AÇYK", "BAR", "HAWA", "TAÝÝAR", "RUGSAT"] else COLORS["text_muted"]
            tk.Label(
                frame,
                text=value,
                font=("Segoe UI", 10, "bold"),
                fg=color,
                bg=COLORS["bg_card"],
                anchor="e"
            ).pack(side=tk.RIGHT)

    def _update_all_displays(self):
        """Ähli ekranlary täzelemek."""
        self._draw_tactical_map()
        self._draw_radar_screen()
        self._update_parameters_display()

    # ══════════════════════════════════════════════════════════
    #  ANİMASİÝA
    # ══════════════════════════════════════════════════════════

    def _start_animation(self):
        """Animasiýany başlatmak."""
        self.animation_running = True
        self._animate()

    def _stop_animation(self):
        """Animasiýany duruzmak."""
        self.animation_running = False

    def _animate(self):
        """Animasiýa loop."""
        if not self.animation_running:
            return

        # Radar aýlanmasy
        if self.system_state["grls_rotating"]:
            self.radar_angle = (self.radar_angle + 5) % 360
            self._draw_radar_screen()

        # Nyşanyň hereketi
        if self.target["exists"] and hasattr(self.target, 'get') and 'vx' in self.target:
            # Nyşany hereket etdirmek
            self.target["x"] += self.target.get("vx", 0)
            self.target["y"] += self.target.get("vy", 0)

            # Aralyk azalýar
            if self.target["distance"] > 0:
                self.target["distance"] -= 50  # Her frame 50m ýakynlaşýar

            # Çäklerden çyksa täzeden başlatmak
            w = self.tactical_canvas.winfo_width() or 800
            h = self.tactical_canvas.winfo_height() or 600
            if self.target["x"] < 0 or self.target["x"] > w or self.target["y"] > h - 100:
                self.target["exists"] = False
                self.system_state["target_detected"] = False
                self.system_state["target_locked"] = False
                self.system_state["missile_ready"] = False
                safe_print("NYSAN YITDI!")

            self._draw_tactical_map()

        # Indiki frame
        self.after(50, self._animate)

    def _animate_missile_launch(self):
        """Raketa uçuryş animasiýasy."""
        if not self.target["exists"]:
            return

        # Başlangyç pozisiýa (FK-2000)
        w = self.tactical_canvas.winfo_width() or 800
        h = self.tactical_canvas.winfo_height() or 600
        start_x, start_y = w//2, h - 50

        # Maksat pozisiýasy
        target_x, target_y = self.target["x"], self.target["y"]

        # Raketa animasiýasy
        steps = 20
        dx = (target_x - start_x) / steps
        dy = (target_y - start_y) / steps

        def animate_step(step):
            if step >= steps:
                # Urgy!
                self._show_hit_effect(target_x, target_y)
                self.target["exists"] = False
                self.system_state["target_detected"] = False
                self.system_state["target_locked"] = False
                safe_print("URGY! NYSAN YOK EDILDI!")
                self._update_all_displays()
                return

            # Raketa pozisiýasy
            missile_x = start_x + dx * step
            missile_y = start_y + dy * step

            # Çyzmak
            self._draw_tactical_map()
            self.tactical_canvas.create_oval(
                missile_x-5, missile_y-5, missile_x+5, missile_y+5,
                fill="#FF4757", outline="#FF4757"
            )
            self.tactical_canvas.create_line(
                missile_x, missile_y, missile_x - dx*2, missile_y - dy*2,
                fill="#FFA502", width=3
            )

            # Indiki ädim
            self.after(50, lambda: animate_step(step + 1))

        animate_step(0)

    def _show_hit_effect(self, x, y):
        """Urgy effekti."""
        # Partlamak effekti
        for i in range(3):
            r = 20 + i * 15
            self.tactical_canvas.create_oval(
                x-r, y-r, x+r, y+r,
                outline="#FF4757", width=3
            )
        self.tactical_canvas.create_text(
            x, y,
            text="💥",
            font=("Segoe UI", 32),
            fill="#FF4757"
        )
        self.after(1000, lambda: self._draw_tactical_map())

    # ══════════════════════════════════════════════════════════
    #  SSENARIÝ ULGAMY
    # ══════════════════════════════════════════════════════════

    def _show_scenarios(self):
        """Ssenariýalar ekranyny görkezmek."""
        if self.scenario_manager is None:
            self.scenario_manager = ScenarioManager(self, self, self.lang)

        # Simulýator ekranyny gizlemek
        for widget in self.winfo_children():
            if widget != self.scenario_manager:
                widget.pack_forget()

        # Ssenariý ýöredijisini görkezmek
        self.scenario_manager.pack(fill=tk.BOTH, expand=True)
        self.scenario_mode = True

    def _hide_scenarios(self):
        """Ssenariýalardan simulýatora dolanmak."""
        if self.scenario_manager:
            self.scenario_manager.pack_forget()

        # Simulýator ekranyny görkezmek
        self._setup_ui()
        self.scenario_mode = False

    def _notify_action(self, action: str):
        """Hereket barada habar bermek (ssenariý üçin)."""
        if self.scenario_mode and self.scenario_manager:
            self.scenario_manager.on_simulator_action(action)

    def create_scenario_target(self, speed: int, altitude: int, distance: int, azimuth: int):
        """Ssenariý üçin nyşan döretmek."""
        self.target = {
            "exists": True,
            "x": 400,
            "y": 100,
            "speed": speed,
            "altitude": altitude,
            "distance": distance,
            "azimuth": azimuth,
        }
        self.system_state["target_detected"] = True
        self._update_all_displays()
