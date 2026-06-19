"""
FK-2000 Bilim Merkezi — Dashboard (Netijeler paneli)
=====================================================
Synag netijeleriniň statistikasy we taryhy.
"""

import tkinter as tk
from app.theme import COLORS, FONTS


class Dashboard(tk.Frame):
    """Synag netijeleri we statistika paneli."""

    def __init__(self, parent, quiz_engine, lang="tm", **kwargs):
        super().__init__(parent, bg=COLORS["bg_primary"], **kwargs)
        self.quiz_engine = quiz_engine
        self.lang = lang
        self._setup_ui()

    def _setup_ui(self):
        self._build_content()

    def _build_content(self):
        for w in self.winfo_children():
            w.destroy()

        container = tk.Frame(self, bg=COLORS["bg_primary"])
        container.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)

        # ── Sözbaşy ──────────────────────────────────────
        title = "Netijeler" if self.lang == "tm" else "Результаты"
        tk.Label(container, text=f"📊  {title}", font=FONTS["h1"],
                 fg=COLORS["accent"], bg=COLORS["bg_primary"],
                 anchor="w").pack(fill=tk.X, pady=(0, 20))

        stats = self.quiz_engine.get_stats()

        # ── Statistika kartlary ──────────────────────────
        cards_frame = tk.Frame(container, bg=COLORS["bg_primary"])
        cards_frame.pack(fill=tk.X, pady=(0, 24))

        cards_data = [
            ("Jemi synag" if self.lang == "tm" else "Всего тестов",
             str(stats["total_tests"]), COLORS["info"]),
            ("Ortaça bal" if self.lang == "tm" else "Средний балл",
             f"{stats['avg_score']}%", COLORS["warning"]),
            ("Iň ýokary" if self.lang == "tm" else "Лучший",
             f"{stats['best_score']}%", COLORS["success"]),
        ]

        for i, (label, value, color) in enumerate(cards_data):
            card = tk.Frame(cards_frame, bg=COLORS["bg_card"],
                            highlightbackground=COLORS["border"],
                            highlightthickness=1)
            card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True,
                      padx=(0 if i == 0 else 8, 0))

            tk.Label(card, text=value, font=FONTS["score"],
                     fg=color, bg=COLORS["bg_card"]).pack(pady=(20, 4))
            tk.Label(card, text=label, font=FONTS["body"],
                     fg=COLORS["text_secondary"],
                     bg=COLORS["bg_card"]).pack(pady=(0, 16))

        # ── Soňky netijeler tablisasy ─────────────────────
        recent_title = "Soňky netijeler" if self.lang == "tm" else "Последние результаты"
        tk.Label(container, text=recent_title, font=FONTS["h3"],
                 fg=COLORS["accent_dim"], bg=COLORS["bg_primary"],
                 anchor="w").pack(fill=tk.X, pady=(0, 12))

        if not stats["recent"]:
            no_text = ("Heniz hiç hili synag geçirilmedik."
                       if self.lang == "tm"
                       else "Тесты ещё не проводились.")
            tk.Label(container, text=no_text, font=FONTS["body"],
                     fg=COLORS["text_muted"], bg=COLORS["bg_primary"],
                     anchor="w").pack(fill=tk.X, pady=20)
            return

        # Tablisa başlygy
        header_frame = tk.Frame(container, bg=COLORS["bg_card"])
        header_frame.pack(fill=tk.X)
        headers = (
            ["Sene", "Bölüm", "Sorag", "Dogry", "Bal", "Wagt"]
            if self.lang == "tm" else
            ["Дата", "Раздел", "Вопросов", "Верно", "Балл", "Время"]
        )
        for h in headers:
            tk.Label(header_frame, text=h, font=("Segoe UI Semibold", 11),
                     fg=COLORS["accent"], bg=COLORS["bg_card"],
                     width=14, anchor="center").pack(side=tk.LEFT, padx=1, ipady=6)

        # Setirler
        for idx, r in enumerate(stats["recent"]):
            bg = COLORS["bg_card"] if idx % 2 == 0 else COLORS["bg_primary"]
            row_frame = tk.Frame(container, bg=bg)
            row_frame.pack(fill=tk.X)

            score_color = (COLORS["success"] if r["score"] >= 80
                           else COLORS["warning"] if r["score"] >= 50
                           else COLORS["danger"])

            mins = int(r.get("time_seconds", 0)) // 60
            secs = int(r.get("time_seconds", 0)) % 60

            values = [
                r.get("date", "—"),
                r.get("section", "—"),
                str(r.get("total", 0)),
                str(r.get("correct", 0)),
                f"{r['score']}%",
                f"{mins}:{secs:02d}",
            ]
            colors = [COLORS["text_secondary"], COLORS["text_primary"],
                      COLORS["text_primary"], COLORS["text_primary"],
                      score_color, COLORS["text_muted"]]

            for val, clr in zip(values, colors):
                tk.Label(row_frame, text=val, font=FONTS["small"],
                         fg=clr, bg=bg, width=14,
                         anchor="center").pack(side=tk.LEFT, padx=1, ipady=4)

    def refresh(self, lang="tm"):
        self.lang = lang
        self._build_content()
