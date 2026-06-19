"""
FK-2000 Bilim Merkezi — Dashboard (Netijeler paneli)
=====================================================
Synag netijeleriniň statistikasy we taryhy — premium dizaýn
(tegelek burçly kartlar, progress ring, reňkli pill tablisa).

Bellik: bu bölüm özbaşdak premium palitra ulanýar (app/ui.py) —
programmanyň galan temasyndan garaşsyz.
"""

import tkinter as tk
from app import ui
from app.ui import C


class Dashboard(tk.Frame):
    """Synag netijeleri we statistika paneli."""

    CONTENT_W = 900  # mazmun sütüniniň iň giňligi (premium "max-width")

    def __init__(self, parent, quiz_engine, lang="tm", **kwargs):
        super().__init__(parent, bg=C["bg"], **kwargs)
        self.quiz_engine = quiz_engine
        self.lang = lang
        self._build_content()

    def _tr(self, tm, ru):
        return tm if self.lang == "tm" else ru

    def _build_content(self):
        for w in self.winfo_children():
            w.destroy()

        outer = tk.Frame(self, bg=C["bg"])
        outer.pack(fill=tk.BOTH, expand=True, padx=48, pady=36)
        container = tk.Frame(outer, bg=C["bg"], width=self.CONTENT_W)
        container.pack(anchor="w")

        # ── Sözbaşy (accent çep çyzyk + subtitle) ────────────
        ui.section_header(
            container,
            self._tr("Netijeler", "Результаты"),
            self._tr("Synag statistikasy we taryhy", "Статистика и история тестов"),
            big=True,
        ).pack(anchor="w", pady=(0, 28))

        stats = self.quiz_engine.get_stats()

        # ── Statistika kartlary (tegelek burç + ring) ────────
        cards = tk.Frame(container, bg=C["bg"])
        cards.pack(anchor="w", pady=(0, 32))
        cw, ch, gap = 200, 122, 16

        ui.stat_card(cards, cw, ch,
                     self._tr("Jemi synag", "Всего тестов"),
                     str(stats["total_tests"]), C["info"]
                     ).pack(side=tk.LEFT, padx=(0, gap))
        ui.stat_card(cards, cw, ch,
                     self._tr("Ortaça bal", "Средний балл"),
                     stats["avg_score"], C["warn"],
                     pct=stats["avg_score"], suffix=self._tr("netije", "балл")
                     ).pack(side=tk.LEFT, padx=(0, gap))
        ui.stat_card(cards, cw, ch,
                     self._tr("Iň ýokary", "Лучший"),
                     stats["best_score"], C["ok"],
                     pct=stats["best_score"], suffix=self._tr("rekord", "рекорд")
                     ).pack(side=tk.LEFT)

        # ── Soňky netijeler ──────────────────────────────────
        ui.section_header(
            container, self._tr("Soňky netijeler", "Последние результаты")
        ).pack(anchor="w", pady=(0, 14))

        if not stats["recent"]:
            empty = ui.card(container)
            empty.pack(anchor="w", fill=tk.X)
            tk.Label(empty,
                     text=self._tr("Heniz hiç hili synag geçirilmedik.",
                                   "Тесты ещё не проводились."),
                     font=(ui.FF, 13), fg=C["text_3"],
                     bg=C["card"], padx=20, pady=24).pack(anchor="w")
            return

        self._build_table(container, stats["recent"])

    def _build_table(self, parent, rows):
        """Tegelek burçly, reňkli pill-li netije tablisasy (Canvas)."""
        cols = (
            [("Sene", 170), ("Bölüm", 210), ("Sorag", 80), ("Dogry", 80),
             ("Bal", 100), ("Wagt", 80)]
            if self.lang == "tm" else
            [("Дата", 170), ("Раздел", 210), ("Вопр.", 80), ("Верно", 80),
             ("Балл", 100), ("Время", 80)]
        )
        tw = sum(w for _, w in cols) + 48
        row_h = 42
        th = 50 + len(rows) * row_h + 14

        cv = tk.Canvas(parent, width=tw, height=th, bg=C["bg"], highlightthickness=0)
        cv.pack(anchor="w")
        ui.round_rect(cv, 1, 1, tw-1, th-1, ui.RADIUS, fill=C["card"], outline=C["border"])

        xs, x = [], 24
        for _, wd in cols:
            xs.append(x)
            x += wd

        for (name, _), xx in zip(cols, xs):
            cv.create_text(xx, 28, text=name.upper(), font=(ui.FF, 10, "bold"),
                           fill=C["text_3"], anchor="w")
        cv.create_line(20, 48, tw-20, 48, fill=C["border_soft"])

        y = 70
        for r in rows:
            sc = ui.score_color(r["score"])
            t_sec = int(r.get("time_seconds", 0))
            vals = [
                r.get("date", "—"),
                r.get("section", "—"),
                str(r.get("total", 0)),
                str(r.get("correct", 0)),
            ]
            for v, xx in zip(vals, xs[:4]):
                col = C["text_3"] if xx == xs[0] else C["text"]
                cv.create_text(xx, y, text=v, font=(ui.FF, 13), fill=col, anchor="w")
            ui.draw_pill(cv, xs[4], y, f"{r['score']}%", sc)
            cv.create_text(xs[5], y, text=f"{t_sec//60}:{t_sec % 60:02d}",
                           font=(ui.FF, 13), fill=C["text_3"], anchor="w")
            if r is not rows[-1]:
                cv.create_line(20, y+21, tw-20, y+21, fill=C["border_soft"])
            y += row_h

    def refresh(self, lang="tm"):
        self.lang = lang
        self._build_content()
