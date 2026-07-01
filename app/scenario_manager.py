"""
FK-2000 Ssenariý Ýöredijisi
============================
Türgenleşik ssenariýalaryny dolandyrmak we ýerine ýetirmek
"""

import tkinter as tk
import time
from app.theme import COLORS, FONTS
from app.scenarios import SCENARIO_1, SCENARIO_2, SCENARIO_3, ScenarioStep

class ScenarioManager(tk.Frame):
    """Ssenariý ýöredijisi - türgenleşik geçirmek."""

    def __init__(self, parent, simulator, lang="tm"):
        super().__init__(parent, bg=COLORS["bg_primary"])
        self.simulator = simulator
        self.lang = lang

        # Häzirki ssenariý
        self.current_scenario = None
        self.current_step = 0
        self.start_time = 0
        self.step_start_time = 0
        self.score = 0
        self.completed_actions = []

        # Timer
        self.timer_running = False
        self.timer_id = None

        # Simulýator bilen baglanyşyk
        self.in_training = False

        self._setup_ui()

    def _setup_ui(self):
        """UI gurluşy."""
        # Başlyk
        header = tk.Frame(self, bg=COLORS["bg_secondary"], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(
            header,
            text="🎯 TÜRGENLEŞIK SSENARIÝASY",
            font=("Sparon", 24, "bold"),
            fg="#9ACD32",
            bg=COLORS["bg_secondary"]
        ).pack(side=tk.LEFT, padx=30, pady=10)

        # Timer we bal
        self.timer_label = tk.Label(
            header,
            text="⏱️ 00:00",
            font=("Segoe UI", 16, "bold"),
            fg="#FFD700",
            bg=COLORS["bg_secondary"]
        )
        self.timer_label.pack(side=tk.RIGHT, padx=30)

        self.score_label = tk.Label(
            header,
            text="⭐ 0 / 1000",
            font=("Segoe UI", 16, "bold"),
            fg="#9ACD32",
            bg=COLORS["bg_secondary"]
        )
        self.score_label.pack(side=tk.RIGHT, padx=20)

        # Esasy mazmun
        self.content_frame = tk.Frame(self, bg=COLORS["bg_primary"])
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Başlangyç ekran
        self._show_scenario_selection()

    def _show_scenario_selection(self):
        """Ssenariý saýlamak ekrany."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        tk.Label(
            self.content_frame,
            text="Ssenariýany Saýlaň",
            font=("Segoe UI", 20, "bold"),
            fg=COLORS["accent"],
            bg=COLORS["bg_primary"]
        ).pack(pady=20)

        # Ssenariý 1
        self._create_scenario_card(
            "🚀 Aşgabatdan Raketa Gelýär",
            "Duşman raketa demirgazykdan gelýär. Şäheri goramaly!",
            "Orta",
            "1000 bal",
            "120 sekunt",
            lambda: self._start_scenario(SCENARIO_1)
        )

        # Ssenariý 2
        self._create_scenario_card(
            "Birnäçe Nyşan",
            "3 sany duşman uçary. Dogry tertipde urmaly!",
            "Kyn",
            "1500 bal",
            "90 sekunt",
            lambda: self._start_scenario(SCENARIO_2)
        )

        # Ssenariý 3
        self._create_scenario_card(
            "Gije Hüjümi — OEO",
            "Gije wagtynda pes beýiklikde uçýan wertolet",
            "Kyn",
            "2000 bal",
            "150 sekunt",
            lambda: self._start_scenario(SCENARIO_3)
        )

    def _create_scenario_card(self, title, desc, difficulty, points, time_limit, command, disabled=False):
        """Ssenariý kartasy."""
        card = tk.Frame(
            self.content_frame,
            bg=COLORS["bg_card"] if not disabled else COLORS["bg_secondary"],
            highlightbackground="#9ACD32" if not disabled else COLORS["border"],
            highlightthickness=2
        )
        card.pack(fill=tk.X, pady=10, padx=50)

        inner = tk.Frame(card, bg=COLORS["bg_card"] if not disabled else COLORS["bg_secondary"])
        inner.pack(fill=tk.BOTH, padx=20, pady=15)

        # Başlyk
        tk.Label(
            inner,
            text=title,
            font=("Segoe UI", 16, "bold"),
            fg=COLORS["accent"] if not disabled else COLORS["text_muted"],
            bg=COLORS["bg_card"] if not disabled else COLORS["bg_secondary"],
            anchor="w"
        ).pack(fill=tk.X)

        # Beýan
        tk.Label(
            inner,
            text=desc,
            font=("Segoe UI", 12),
            fg=COLORS["text_secondary"] if not disabled else COLORS["text_muted"],
            bg=COLORS["bg_card"] if not disabled else COLORS["bg_secondary"],
            anchor="w"
        ).pack(fill=tk.X, pady=(5, 10))

        # Maglumatlar
        info_frame = tk.Frame(inner, bg=COLORS["bg_card"] if not disabled else COLORS["bg_secondary"])
        info_frame.pack(fill=tk.X)

        for label, value in [("📊 Kynlyk:", difficulty), ("⭐ Bal:", points), ("⏱️ Wagt:", time_limit)]:
            f = tk.Frame(info_frame, bg=COLORS["bg_card"] if not disabled else COLORS["bg_secondary"])
            f.pack(side=tk.LEFT, padx=(0, 20))
            tk.Label(f, text=label, font=("Segoe UI", 10),
                    fg=COLORS["text_muted"],
                    bg=COLORS["bg_card"] if not disabled else COLORS["bg_secondary"]).pack(side=tk.LEFT)
            tk.Label(f, text=value, font=("Segoe UI", 10, "bold"),
                    fg=COLORS["text_primary"] if not disabled else COLORS["text_muted"],
                    bg=COLORS["bg_card"] if not disabled else COLORS["bg_secondary"]).pack(side=tk.LEFT, padx=(5, 0))

        # Düwme
        if not disabled and command:
            btn = tk.Label(
                inner,
                text="▶ BAŞLAMAK",
                font=("Segoe UI", 12, "bold"),
                fg="#FFF",
                bg="#4A5D23",
                cursor="hand2",
                padx=20,
                pady=8
            )
            btn.pack(pady=(10, 0))
            btn.bind("<Button-1>", lambda e: command())
            btn.bind("<Enter>", lambda e: btn.config(bg="#5E7C3A"))
            btn.bind("<Leave>", lambda e: btn.config(bg="#4A5D23"))
        else:
            tk.Label(
                inner,
                text="🔒 ENTEK TAÝÝAR DÄL",
                font=("Segoe UI", 11),
                fg=COLORS["text_muted"],
                bg=COLORS["bg_card"] if not disabled else COLORS["bg_secondary"]
            ).pack(pady=(10, 0))

    def _start_scenario(self, scenario):
        """Ssenariýany başlatmak."""
        self.current_scenario = scenario
        self.current_step = 0
        self.score = 0
        self.completed_actions = []
        self.start_time = time.time()

        # Ssenariýa görä nyşan döretmek
        if scenario.id == "ashgabat_missile_1":
            if self.simulator:
                self.simulator.create_scenario_target(
                    speed=800, altitude=8000, distance=25000,
                    azimuth=0, target_type="ballistik"
                )
        elif scenario.id == "multiple_targets":
            if self.simulator:
                self.simulator.create_scenario_target(
                    speed=900, altitude=6000, distance=10000,
                    azimuth=45, target_type="uçar"
                )
        elif scenario.id == "night_attack":
            if self.simulator:
                self.simulator.create_scenario_target(
                    speed=250, altitude=500, distance=12000,
                    azimuth=270, target_type="wertolet"
                )

        # Briefing görkezmek
        self._show_briefing()

    def _show_briefing(self):
        """Briefing ekrany."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        # Briefing teksti
        text_widget = tk.Text(
            self.content_frame,
            bg=COLORS["bg_card"],
            fg=COLORS["text_primary"],
            font=("Consolas", 11),
            wrap=tk.WORD,
            padx=20,
            pady=20,
            relief=tk.FLAT,
            highlightthickness=2,
            highlightbackground="#9ACD32"
        )
        text_widget.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        text_widget.insert("1.0", self.current_scenario.briefing)
        text_widget.config(state=tk.DISABLED)

        # Başlamak düwmesi
        btn = tk.Label(
            self.content_frame,
            text="✓ DÜŞÜNDIM, BAŞLALYŇ!",
            font=("Segoe UI", 14, "bold"),
            fg="#FFF",
            bg="#4A5D23",
            cursor="hand2",
            padx=30,
            pady=12
        )
        btn.pack()
        btn.bind("<Button-1>", lambda e: self._start_steps())
        btn.bind("<Enter>", lambda e: btn.config(bg="#5E7C3A"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#4A5D23"))

    def _start_steps(self):
        """Ädimme-ädim türgenleşigi başlatmak."""
        self.step_start_time = time.time()
        self.in_training = True
        self._start_timer()

        # Ssenariý overlay-ini gizläp, simulýatory görkezmek
        # Diňe guidance panelini (ýokary) we timer/bal (header) saklaýarys
        self.place_forget()

        # Simulýatoryň guidance panelinde maslahat görkezýäris
        self._update_guidance_on_simulator()

    def _show_current_step(self):
        """Häzirki ädimi görkezmek."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        if self.current_step >= len(self.current_scenario.steps):
            self._show_results()
            return

        step = self.current_scenario.steps[self.current_step]

        # Ädim maglumaty
        header = tk.Frame(self.content_frame, bg=COLORS["bg_card"])
        header.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            header,
            text=f"ÄDIM {step.step_number}/{len(self.current_scenario.steps)}",
            font=("Segoe UI", 12, "bold"),
            fg=COLORS["text_muted"],
            bg=COLORS["bg_card"]
        ).pack(pady=(10, 5))

        tk.Label(
            header,
            text=step.title,
            font=("Segoe UI", 18, "bold"),
            fg="#9ACD32",
            bg=COLORS["bg_card"]
        ).pack(pady=(0, 5))

        tk.Label(
            header,
            text=step.description,
            font=("Segoe UI", 13),
            fg=COLORS["text_secondary"],
            bg=COLORS["bg_card"]
        ).pack(pady=(0, 10))

        # Maslahatlar
        hints_frame = tk.Frame(self.content_frame, bg=COLORS["bg_card"])
        hints_frame.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            hints_frame,
            text="💡 MASLAHATLAR:",
            font=("Segoe UI", 12, "bold"),
            fg=COLORS["accent"],
            bg=COLORS["bg_card"],
            anchor="w"
        ).pack(fill=tk.X, padx=20, pady=(10, 5))

        for hint in step.hints:
            tk.Label(
                hints_frame,
                text=hint,
                font=("Segoe UI", 11),
                fg=COLORS["text_primary"],
                bg=COLORS["bg_card"],
                anchor="w"
            ).pack(fill=tk.X, padx=30, pady=2)

        tk.Frame(hints_frame, bg=COLORS["bg_card"], height=10).pack()

    def _update_guidance_on_simulator(self):
        """Simulýatoryň guidance panelinde häzirki ädimi görkezmek."""
        if self.current_step >= len(self.current_scenario.steps):
            self._show_results_overlay()
            return

        step = self.current_scenario.steps[self.current_step]
        step_text = f"ÄDIM {step.step_number}/{len(self.current_scenario.steps)}: {step.title} — {step.description}"
        actions_text = " -> ".join([self._translate_action(a) for a in step.required_actions])

        if self.simulator:
            self.simulator.show_guidance(step_text, actions_text)

    def _show_simulator_with_guidance(self):
        """Ädim tamamlananda guidance-i täzelemek."""
        self._update_guidance_on_simulator()

    def _translate_action(self, action: str) -> str:
        """Hereket adyny terjime etmek."""
        translations = {
            "power_on": "Elektrik açmak",
            "combat_mode": "Söweş düzgüni",
            "rlsn_on": "RLSN açmak",
            "rlsn_rotate": "RLSN aýlanma",
            "target_detected": "Nyşan tapmak",
            "rlso_on": "RLSO açmak",
            "rlso_track": "RLSO tutmak",
            "fire_permission": "Atyş rugsady",
            "missile_ready": "Raketa taýýar",
            "fire_missile": "Raketa uçurmak",
            "fire_cannon": "Ot atyş",
            "oeo_on": "OEO açmak",
            "oeo_ir": "IR kamera",
            "oeo_laser": "Lazer aralyk",
            "oeo_mode": "Kamera düzgüni",
        }
        return translations.get(action, action)

    def on_simulator_action(self, action: str):
        """Simulýatordan hereket bildirişi."""
        if not self.in_training or self.current_step >= len(self.current_scenario.steps):
            return

        step = self.current_scenario.steps[self.current_step]

        # Hereket gerek bolsa we entek tamamlanmadyk bolsa
        if action in step.required_actions and action not in self.completed_actions:
            self.completed_actions.append(action)

            # Ähli gerek bolan hereketler tamamlandymy?
            if all(a in self.completed_actions for a in step.required_actions):
                self._complete_step()

    def _complete_step(self):
        """Ädimi tamamlamak."""
        step = self.current_scenario.steps[self.current_step]

        # Bal goşmak
        elapsed = time.time() - self.step_start_time
        time_bonus = max(0, int((step.time_limit - elapsed) * 2))
        step_score = step.points + time_bonus
        self.score += step_score

        # Indiki ädim
        self.current_step += 1
        self.step_start_time = time.time()
        self.completed_actions = []

        # Ssenariý 3-de puşka ädimi üçin ýakyn nyşan döretmek
        if (self.current_scenario and
            self.current_step < len(self.current_scenario.steps)):
            next_step = self.current_scenario.steps[self.current_step]
            if "fire_cannon" in next_step.required_actions and self.simulator:
                # Ýakyn aralykda nyşan döretmek (puşka aralygy ≤1.5km)
                self.simulator.create_scenario_target(
                    speed=100, altitude=300, distance=1200,
                    azimuth=45, target_type="wertolet"
                )
                # Nyşany awtomatik detect etmek (eýýäm RLSO yzarlaýar)
                self.simulator.system_state["target_detected"] = True
                self.simulator._notify_action("target_detected")

        self._update_score_display()
        self._show_simulator_with_guidance()

    def _show_results_overlay(self):
        """Netijäni simulýatoryň üstünde overlay hökmünde görkezmek."""
        self._stop_timer()
        self.in_training = False

        # Simulýatoryň guidance panelini gizlemek
        if self.simulator:
            self.simulator.hide_guidance()

        # Overlay — yzky fona ýerleşdirýäris
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        total_time = time.time() - self.start_time
        percentage = int((self.score / self.current_scenario.total_points) * 100)

        # Netije paneli
        score_color = "#00FF41" if percentage >= 80 else "#FFD700" if percentage >= 60 else "#FF4757"

        tk.Label(
            self.content_frame,
            text="TÜRGENLEŞIK TAMAMLANDY!",
            font=("Consolas", 22, "bold"),
            fg="#9ACD32", bg=COLORS["bg_primary"]
        ).pack(pady=20)

        tk.Label(
            self.content_frame,
            text=f"{self.score} / {self.current_scenario.total_points}  ({percentage}%)",
            font=("Consolas", 36, "bold"),
            fg=score_color, bg=COLORS["bg_primary"]
        ).pack(pady=10)

        mins = int(total_time // 60)
        secs = int(total_time % 60)
        tk.Label(
            self.content_frame,
            text=f"Wagt: {mins:02d}:{secs:02d}",
            font=("Consolas", 14), fg=COLORS["text_secondary"],
            bg=COLORS["bg_primary"]
        ).pack(pady=10)

        # Düwmeler
        buttons_frame = tk.Frame(self.content_frame, bg=COLORS["bg_primary"])
        buttons_frame.pack(pady=20)

        btn1 = tk.Label(
            buttons_frame, text="GAÝTADAN SYNAP GÖRMEK",
            font=("Consolas", 12, "bold"), fg="#FFF", bg="#4A5D23",
            cursor="hand2", padx=20, pady=10
        )
        btn1.pack(side=tk.LEFT, padx=10)
        btn1.bind("<Button-1>", lambda e: self._restart_scenarios())
        btn1.bind("<Enter>", lambda e: btn1.config(bg="#5E7C3A"))
        btn1.bind("<Leave>", lambda e: btn1.config(bg="#4A5D23"))

        btn2 = tk.Label(
            buttons_frame, text="SIMULÝATORA DOLAN",
            font=("Consolas", 12, "bold"), fg="#FFF", bg="#2C3E50",
            cursor="hand2", padx=20, pady=10
        )
        btn2.pack(side=tk.LEFT, padx=10)
        btn2.bind("<Button-1>", lambda e: self._back_to_simulator())
        btn2.bind("<Enter>", lambda e: btn2.config(bg="#34495E"))
        btn2.bind("<Leave>", lambda e: btn2.config(bg="#2C3E50"))

        # Overlay hökmünde üstünde görkezmek
        self.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.lift()

    def _restart_scenarios(self):
        """Ssenariý saýlama ekranyna dolanmak."""
        self.in_training = False
        self.current_scenario = None
        self.current_step = 0
        self.completed_actions = []
        self._show_scenario_selection()
        self.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.lift()

    def _show_results(self):
        """Netije ekrany (eski usul — overlay-e ugradýar)."""
        self._show_results_overlay()

    def _start_timer(self):
        """Timer başlatmak."""
        self.timer_running = True
        self._update_timer()

    def _stop_timer(self):
        """Timer duruzmak."""
        self.timer_running = False
        if self.timer_id:
            self.after_cancel(self.timer_id)

    def _update_timer(self):
        """Timer täzelemek."""
        if not self.timer_running:
            return

        elapsed = time.time() - self.start_time
        remaining = max(0, self.current_scenario.time_limit - elapsed)

        mins = int(remaining // 60)
        secs = int(remaining % 60)

        color = "#FF4757" if remaining < 30 else "#FFD700" if remaining < 60 else "#00FF41"

        # Eger overlay modda bolsa — öz timer label-ini täzele
        try:
            self.timer_label.config(text=f"{mins:02d}:{secs:02d}", fg=color)
        except tk.TclError:
            pass

        # Simulýatoryň guidance panelini hem täzele (her 1 sek)
        if self.in_training and int(elapsed) != getattr(self, '_last_guidance_update', -1):
            self._last_guidance_update = int(elapsed)
            self._update_guidance_on_simulator()

        if remaining <= 0:
            self._timeout()
            return

        try:
            self.timer_id = self.after(500, self._update_timer)
        except tk.TclError:
            self.timer_running = False

    def _timeout(self):
        """Wagt gutardy."""
        self._stop_timer()
        self._show_results_overlay()

    def _update_score_display(self):
        """Bal görkezijisini täzelemek."""
        self.score_label.config(
            text=f"⭐ {self.score} / {self.current_scenario.total_points}"
        )

    def _back_to_simulator(self):
        """Simulýatora dolanmak."""
        self._stop_timer()
        self.in_training = False
        self.current_scenario = None
        self.current_step = 0
        self.completed_actions = []

        # Guidance-i gizle we simulýatora dolan
        if self.simulator:
            self.simulator.hide_guidance()
            self.simulator._hide_scenarios()
