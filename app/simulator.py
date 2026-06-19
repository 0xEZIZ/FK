"""
FK-2000 Real Simulýator
========================
Real FK-2000 kabinasynyň 2D interaktiw simulýatory.
Ähli düwmeler, ekranlar we proseduralar real tehnikanyň özi ýaly.
"""

import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk
from app.theme import COLORS, FONTS

class FK2000Simulator(tk.Frame):
    """FK-2000 Real Kabina Simulýatory."""

    def __init__(self, parent, docs_dir: str, lang: str = "tm"):
        super().__init__(parent, bg=COLORS["bg_primary"])
        self.docs_dir = Path(docs_dir)
        self.lang = lang
        self.images_dir = self.docs_dir.parent / "ru" / "images"

        # Ulgam ýagdaýy
        self.system_state = {
            "power_on": False,
            "grls_active": False,
            "nrls_active": False,
            "oee_active": False,
            "combat_mode": False,
            "target_locked": False,
            "missile_ready": False,
        }

        # Nyşan maglumatlary
        self.target = None

        # Surat keşi
        self._image_cache = {}

        self._setup_ui()

    def _setup_ui(self):
        """Esasy UI gurluşy."""
        # Başlyk
        header = tk.Frame(self, bg=COLORS["bg_secondary"], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(
            header,
            text="🎮 FK-2000 REAL SIMULÝATOR",
            font=("Sparon", 28, "bold"),
            fg="#9ACD32",
            bg=COLORS["bg_secondary"]
        ).pack(pady=10)

        # Esasy mazmun
        content = tk.Frame(self, bg=COLORS["bg_primary"])
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Sol tarap - Dolandyryş paneli
        self._create_control_panel(content)

        # Orta - Esasy ekran (karta we radar)
        self._create_main_display(content)

        # Sag tarap - Parametrler we statistika
        self._create_info_panel(content)

    def _create_control_panel(self, parent):
        """Sol tarap - Dolandyryş paneli (düwmeler)."""
        panel = tk.Frame(parent, bg=COLORS["bg_card"], width=280)
        panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        panel.pack_propagate(False)

        # Başlyk
        tk.Label(
            panel,
            text="⚙️ DOLANDYRYŞ PANELI",
            font=("Segoe UI", 14, "bold"),
            fg=COLORS["accent"],
            bg=COLORS["bg_card"]
        ).pack(pady=(15, 10))

        tk.Frame(panel, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=10)

        # Elektrik üpjünçiligi
        self._create_section_label(panel, "🔌 ELEKTRIK")
        self.power_btn = self._create_toggle_button(
            panel, "AÇYK/ÝAPYK", self._toggle_power, False
        )

        tk.Frame(panel, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=10, pady=10)

        # Radar ulgamlary
        self._create_section_label(panel, "📡 RADAR ULGAMLARY")
        self.grls_btn = self._create_toggle_button(
            panel, "GRLS (Gözleg)", self._toggle_grls, False
        )
        self.nrls_btn = self._create_toggle_button(
            panel, "NRLS (Nyşana alş)", self._toggle_nrls, False
        )

        tk.Frame(panel, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=10, pady=10)

        # OEE
        self._create_section_label(panel, "👁️ OPTIKI-ELEKTRON")
        self.oee_btn = self._create_toggle_button(
            panel, "OEE", self._toggle_oee, False
        )

        tk.Frame(panel, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=10, pady=10)

        # Sowuş düzgüni
        self._create_section_label(panel, "⚔️ SOWUŞ DÜZGÜNI")
        self.combat_btn = self._create_toggle_button(
            panel, "SOWUŞ AÇYK", self._toggle_combat, False
        )

        tk.Frame(panel, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=10, pady=10)

        # Atyş
        self._create_section_label(panel, "🚀 ATYŞ")
        self.fire_btn = self._create_action_button(
            panel, "RAKETA UÇUR", self._fire_missile, COLORS["danger"]
        )

        # Boşluk
        tk.Frame(panel, bg=COLORS["bg_card"]).pack(fill=tk.BOTH, expand=True)

        # Aşaky - Reset
        self.reset_btn = self._create_action_button(
            panel, "🔄 TÄZEDEN BAŞLA", self._reset_simulator, COLORS["text_muted"]
        )

    def _create_section_label(self, parent, text):
        """Bölüm başlygy."""
        tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 11, "bold"),
            fg=COLORS["text_secondary"],
            bg=COLORS["bg_card"],
            anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(10, 5))

    def _create_toggle_button(self, parent, text, command, initial_state):
        """Toggle düwme (ON/OFF)."""
        btn_frame = tk.Frame(parent, bg=COLORS["bg_card"])
        btn_frame.pack(fill=tk.X, padx=15, pady=3)

        btn = tk.Label(
            btn_frame,
            text=text,
            font=("Segoe UI", 10),
            fg="#FFF" if initial_state else COLORS["text_muted"],
            bg="#2d5016" if initial_state else COLORS["bg_secondary"],
            cursor="hand2",
            padx=12,
            pady=8,
            relief=tk.RAISED if initial_state else tk.FLAT
        )
        btn.pack(fill=tk.X)

        btn.bind("<Button-1>", lambda e: command())

        return btn

    def _create_action_button(self, parent, text, command, color):
        """Hereket düwmesi."""
        btn = tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 11, "bold"),
            fg="#FFF",
            bg=color,
            cursor="hand2",
            padx=12,
            pady=10
        )
        btn.pack(fill=tk.X, padx=15, pady=5)

        btn.bind("<Button-1>", lambda e: command())
        btn.bind("<Enter>", lambda e: btn.config(bg=self._darken_color(color)))
        btn.bind("<Leave>", lambda e: btn.config(bg=color))

        return btn

    def _darken_color(self, color):
        """Reňki garaňklaşdyrmak."""
        if color == COLORS["danger"]:
            return "#CC0000"
        return COLORS["bg_hover"]

    def _create_main_display(self, parent):
        """Orta - Esasy ekran."""
        display = tk.Frame(parent, bg=COLORS["bg_primary"])
        display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Canvas - Karta we radar
        self.canvas = tk.Canvas(
            display,
            bg="#0a0e1a",
            highlightthickness=2,
            highlightbackground="#9ACD32"
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Başlangyç tekst
        self.canvas.create_text(
            400, 300,
            text="⚡ ELEKTRIK ÜPJÜNÇILIGINI IŞE GOŞ",
            font=("Segoe UI", 20),
            fill=COLORS["text_muted"],
            tags="startup_text"
        )

    def _create_info_panel(self, parent):
        """Sag tarap - Parametrler."""
        panel = tk.Frame(parent, bg=COLORS["bg_card"], width=280)
        panel.pack(side=tk.LEFT, fill=tk.Y, padx=(10, 0))
        panel.pack_propagate(False)

        # Başlyk
        tk.Label(
            panel,
            text="📊 ULGAM ÝAGDAÝY",
            font=("Segoe UI", 14, "bold"),
            fg=COLORS["accent"],
            bg=COLORS["bg_card"]
        ).pack(pady=(15, 10))

        tk.Frame(panel, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=10)

        # Ýagdaý maglumatlary
        self.status_frame = tk.Frame(panel, bg=COLORS["bg_card"])
        self.status_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        self._update_status_display()

    def _update_status_display(self):
        """Ýagdaý maglumatlaryny täzelemek."""
        # Öňki widgetleri aýyr
        for widget in self.status_frame.winfo_children():
            widget.destroy()

        # Täze ýagdaý
        statuses = [
            ("🔌 Elektrik", self.system_state["power_on"]),
            ("📡 GRLS", self.system_state["grls_active"]),
            ("🎯 NRLS", self.system_state["nrls_active"]),
            ("👁️ OEE", self.system_state["oee_active"]),
            ("⚔️ Sowuş", self.system_state["combat_mode"]),
            ("🎯 Nyşan tutuldy", self.system_state["target_locked"]),
            ("🚀 Raketa taýýar", self.system_state["missile_ready"]),
        ]

        for label, active in statuses:
            self._create_status_item(label, active)

    def _create_status_item(self, label, active):
        """Ýagdaý elementi."""
        frame = tk.Frame(self.status_frame, bg=COLORS["bg_card"])
        frame.pack(fill=tk.X, pady=3)

        tk.Label(
            frame,
            text=label,
            font=("Segoe UI", 10),
            fg=COLORS["text_primary"],
            bg=COLORS["bg_card"],
            anchor="w"
        ).pack(side=tk.LEFT)

        indicator = "🟢" if active else "🔴"
        tk.Label(
            frame,
            text=indicator,
            font=("Segoe UI", 12),
            bg=COLORS["bg_card"]
        ).pack(side=tk.RIGHT)

    # ══════════════════════════════════════════════════════════
    #  DOLANDYRYŞ FUNKSIÝALARY
    # ══════════════════════════════════════════════════════════

    def _toggle_power(self):
        """Elektrik üpjünçiligini açmak/ýapmak."""
        self.system_state["power_on"] = not self.system_state["power_on"]

        if self.system_state["power_on"]:
            self._update_button_state(self.power_btn, True, "AÇYK")
            self.canvas.delete("startup_text")
            self._draw_initial_display()
        else:
            self._update_button_state(self.power_btn, False, "ÝAPYK")
            # Ähli ulgamlary öçür
            self.system_state["grls_active"] = False
            self.system_state["nrls_active"] = False
            self.system_state["oee_active"] = False
            self.system_state["combat_mode"] = False
            self._update_all_buttons()
            self.canvas.delete("all")
            self.canvas.create_text(
                400, 300,
                text="⚡ ELEKTRIK ÜPJÜNÇILIGINI IŞE GOŞ",
                font=("Segoe UI", 20),
                fill=COLORS["text_muted"],
                tags="startup_text"
            )

        self._update_status_display()

    def _toggle_grls(self):
        """GRLS (Gözleg RLS) açmak/ýapmak."""
        if not self.system_state["power_on"]:
            return

        self.system_state["grls_active"] = not self.system_state["grls_active"]
        self._update_button_state(self.grls_btn, self.system_state["grls_active"], "GRLS")
        self._update_status_display()

        if self.system_state["grls_active"]:
            self._activate_grls()

    def _toggle_nrls(self):
        """NRLS (Nyşana alş RLS) açmak/ýapmak."""
        if not self.system_state["power_on"]:
            return

        self.system_state["nrls_active"] = not self.system_state["nrls_active"]
        self._update_button_state(self.nrls_btn, self.system_state["nrls_active"], "NRLS")
        self._update_status_display()

    def _toggle_oee(self):
        """OEE açmak/ýapmak."""
        if not self.system_state["power_on"]:
            return

        self.system_state["oee_active"] = not self.system_state["oee_active"]
        self._update_button_state(self.oee_btn, self.system_state["oee_active"], "OEE")
        self._update_status_display()

    def _toggle_combat(self):
        """Sowuş düzgünini açmak/ýapmak."""
        if not self.system_state["power_on"]:
            return

        self.system_state["combat_mode"] = not self.system_state["combat_mode"]
        self._update_button_state(self.combat_btn, self.system_state["combat_mode"], "SOWUŞ")
        self._update_status_display()

    def _fire_missile(self):
        """Raketa uçurmak."""
        if not self.system_state["missile_ready"]:
            return

        print("🚀 RAKETA UÇURYLDY!")
        # TODO: Raketa animasiýasy

    def _reset_simulator(self):
        """Simulýatory täzeden başlatmak."""
        self.system_state = {
            "power_on": False,
            "grls_active": False,
            "nrls_active": False,
            "oee_active": False,
            "combat_mode": False,
            "target_locked": False,
            "missile_ready": False,
        }
        self._update_all_buttons()
        self.canvas.delete("all")
        self.canvas.create_text(
            400, 300,
            text="⚡ ELEKTRIK ÜPJÜNÇILIGINI IŞE GOŞ",
            font=("Segoe UI", 20),
            fill=COLORS["text_muted"],
            tags="startup_text"
        )
        self._update_status_display()

    def _update_button_state(self, button, active, text):
        """Düwme ýagdaýyny täzelemek."""
        button.config(
            fg="#FFF" if active else COLORS["text_muted"],
            bg="#2d5016" if active else COLORS["bg_secondary"],
            relief=tk.RAISED if active else tk.FLAT
        )

    def _update_all_buttons(self):
        """Ähli düwmeleri täzelemek."""
        self._update_button_state(self.power_btn, self.system_state["power_on"], "POWER")
        self._update_button_state(self.grls_btn, self.system_state["grls_active"], "GRLS")
        self._update_button_state(self.nrls_btn, self.system_state["nrls_active"], "NRLS")
        self._update_button_state(self.oee_btn, self.system_state["oee_active"], "OEE")
        self._update_button_state(self.combat_btn, self.system_state["combat_mode"], "COMBAT")

    # ══════════════════════════════════════════════════════════
    #  ÇYZMAK FUNKSIÝALARY
    # ══════════════════════════════════════════════════════════

    def _draw_initial_display(self):
        """Başlangyç ekran."""
        self.canvas.delete("all")

        # Karta - Aşgabat
        self.canvas.create_text(
            400, 50,
            text="🗺️ AŞGABAT - GORAG ZOLAKY",
            font=("Segoe UI", 16, "bold"),
            fill="#9ACD32"
        )

        # FK-2000 pozisiýasy
        self.canvas.create_oval(
            350, 500, 450, 600,
            outline="#9ACD32",
            width=3,
            tags="fk2000"
        )
        self.canvas.create_text(
            400, 550,
            text="🚀\nFK-2000",
            font=("Segoe UI", 12, "bold"),
            fill="#9ACD32",
            tags="fk2000"
        )

    def _activate_grls(self):
        """GRLS işe goşmak - radar çyzmak."""
        # Radar aýlawy
        self.canvas.create_oval(
            200, 300, 600, 700,
            outline="#9ACD32",
            width=2,
            dash=(5, 5),
            tags="grls_range"
        )

        # Radar şöhlesi (aýlanýar)
        # TODO: Animasiýa goşmak
