"""
FK-2000 Upravleniye (Dolandyryş) Paneli
========================================
upravleniya.jpg esasynda 1000% tkinter Canvas bilen gaýtadan döredilen.
Aýratyn penjire (Toplevel) açylýar — doly ekran.
7 sany esasy bölüm:
  1) Ýokarky header menýu bar
  2) Çep ýokarky — ulgam sazlamalary, AZ2 maglumat
  3) Çep aşaky — habarlar žurnaly (tablar bilen)
  4) Aşaky merkez — nyşanlar tablisasy
  5) Merkezi radar ekrany
  6) Sag ýokarky — nyşan maglumatlary (Tgt1, Tgt2) — DOLY meňzeş
  7) Sag aşaky — LPU/PPU dolandyryş paneli
"""

import tkinter as tk
import math
import time
import random
from app.upr_backend import UprBackend
import ctypes
from datetime import datetime


# ── Upravleniya.jpg Hususy Reňk Palitrasy ──
UP = {
    "bg":               "#011E10",
    "bg_dark":          "#001208",
    "bg_panel":         "#012A16",
    "bg_header":        "#082E18",
    "bg_screen":        "#000800",
    "bg_cell":          "#012818",
    "bg_cell_alt":      "#013820",
    "bg_cell_hi":       "#024830",
    "bg_button":        "#013A20",
    "bg_button_hi":     "#025030",
    "bg_tab_on":        "#015030",
    "bg_tab_off":       "#011A0C",
    "bg_input":         "#001A0D",
    "bg_dropdown":      "#001E10",

    # Radar
    "radar_bg":         "#000A02",
    "radar_grid":       "#0C3E1E",
    "radar_ring":       "#0E4222",
    "radar_text":       "#1E6034",
    "radar_sweep":      "#10803C",
    "radar_target":     "#30FF50",
    "radar_sector":     "#0A3018",
    "radar_cross":      "#0E4222",

    # Tekst reňkleri
    "t_green":          "#00FF41",
    "t_green2":         "#80D890",
    "t_green3":         "#50A868",
    "t_green4":         "#307848",
    "t_yellow":         "#E0D020",
    "t_amber":          "#FFB000",
    "t_white":          "#D8F0E0",
    "t_cyan":           "#40D0C0",
    "t_red":            "#FF3030",
    "t_gray":           "#506858",
    "t_header":         "#88B898",
    "t_dim":            "#385848",

    # Çyzyk/border
    "b_green":          "#0C4828",
    "b_bright":         "#14703E",
    "b_dark":           "#062814",
    "b_red":            "#802020",

    # Indikatorlar
    "ind_green":        "#30D040",
    "ind_yellow":       "#D0C020",
    "ind_red":          "#FF3030",
    "ind_orange":       "#E08020",
    "ind_gray":         "#405848",

    # Bar
    "bar_yellow":       "#C0B020",
    "bar_green":        "#20A030",
    "bar_bg":           "#0A2818",
}

# Ýerleşiş proporsiyalary (suratdan hasaplanan)
# Surat ölçegi: takmynan 1138 x 640
# Header: 0-24px
# Çep panel: x=0-340, y=24-370 (Bölüm 2)
# Çep aşaky: x=0-340, y=370-550 (Bölüm 3)
# Radar: x=340-770, y=24-550 (Bölüm 5)
# Tablisa tabs: x=0-340, y=550-570 (Bölüm 4 tabs)
# Tablisa: x=0-770, y=570-640 (Bölüm 4)
# Sag ýokarky: x=770-1138, y=24-420 (Bölüm 6)
# Sag aşaky: x=770-1138, y=420-640 (Bölüm 7)

# Proporsiýalar (0-1 aralygynda)
L = {
    "left_w": 0.30,      # Çep panel giňligi
    "right_w": 0.25,     # Sag panel giňligi
    "header_h": 0.038,   # Header beýikligi
    "sect2_h": 0.52,     # Çep ýokarky (Bölüm 2) beýikligi (mazmuny - header)
    "sect3_h": 0.28,     # Çep aşaky (Bölüm 3) beýikligi
    "table_tab_h": 0.032, # Tablisa tab beýikligi
    "table_h": 0.12,     # Tablisa beýikligi
    "sect6_h": 0.60,     # Sag ýokarky (Bölüm 6) beýikligi
    "sect7_h": 0.40,     # Sag aşaky (Bölüm 7) beýikligi
}


def _open_upravleniye_window(root, lang="tm"):
    """Dolandyryş panelini aýratyn penjirde açýar."""
    win = tk.Toplevel(root)
    win.title("FK-2000 — Dolandyryş Paneli" if lang == "tm" else "FK-2000 — Панель управления")
    win.geometry("1400x800")
    win.minsize(1100, 650)
    win.configure(bg=UP["bg"])

    # Fullscreen
    try:
        win.state("zoomed")
    except Exception:
        pass

    # Dark title bar (Windows 10/11)
    try:
        win.update()
        hwnd = ctypes.windll.user32.GetParent(win.winfo_id())
        if hwnd == 0:
            hwnd = win.winfo_id()
        dark = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark), ctypes.sizeof(dark))
        color = ctypes.c_int(0x102A01)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(color), ctypes.sizeof(color))
    except Exception:
        pass

    # Icon
    try:
        import sys
        from pathlib import Path
        if getattr(sys, 'frozen', False):
            base = Path(sys._MEIPASS)
        else:
            base = Path(__file__).parent.parent
        icon_path = base / "app_icon.ico"
        if icon_path.exists():
            win.iconbitmap(str(icon_path))
    except Exception:
        pass

    panel = _UprFullPanel(win, lang)
    panel.pack(fill=tk.BOTH, expand=True)

    return win


class _UprFullPanel(tk.Frame):
    """Doly ekran dolandyryş paneli."""

    def __init__(self, parent, lang="tm"):
        super().__init__(parent, bg=UP["bg"])
        self.lang = lang
        self._running = True
        self._anim_id = None
        self._sweep = 0.0
        self._t0 = time.time()

        # Ulgam ýagdaýy
        self._d = {
            "msgs": [],
            "tgts": [],
            "rockets": {},
        }
        self.backend = UprBackend()
        self._cv = tk.Canvas(self, bg=UP["bg"], highlightthickness=0)
        self._cv.pack(fill=tk.BOTH, expand=True)
        self._cv.bind("<Button-1>", self._on_click)
        self.last_t = time.time()

        self._tick()

    def _on_click(self, event):
        W = self._cv.winfo_width()
        H = self._cv.winfo_height()
        hdr_h = max(24, int(H * L["header_h"]))
        left_w = int(W * L["left_w"])
        right_w = int(W * L["right_w"])
        center_w = W - left_w - right_w
        x2 = left_w + center_w
        y6 = hdr_h + int((H - hdr_h) * 0.62)
        
        # Section 7 clicks
        if event.x > x2 and event.y > y6:
            # Simplistic hit boxes based on Sect7 drawing
            # Check for Боев вкл (Power)
            bx1, by1 = x2 + 10, y6 + 40
            if bx1 <= event.x <= bx1 + 60 and by1 <= event.y <= by1 + 25:
                self.backend.toggle("boev_vkl")
            # БД (Combat mode)
            if bx1 + 70 <= event.x <= bx1 + 130 and by1 <= event.y <= by1 + 25:
                self.backend.toggle("bd")
            
            # РЛСО вкл
            by_rlso = y6 + 90
            if bx1 <= event.x <= bx1 + 60 and by_rlso <= event.y <= by_rlso + 25:
                self.backend.toggle("rlso")
            # РЛСН вкл
            if bx1 + 70 <= event.x <= bx1 + 130 and by_rlso <= event.y <= by_rlso + 25:
                self.backend.toggle("rlsn")
                
            # Подг ЛПУ / ППУ
            by_podg = y6 + 140
            if bx1 <= event.x <= bx1 + 60 and by_podg <= event.y <= by_podg + 25:
                self.backend.toggle("lpu_podg")
            if bx1 + 70 <= event.x <= bx1 + 130 and by_podg <= event.y <= by_podg + 25:
                self.backend.toggle("ppu_podg")
                
            # Пуск ракеты TGT1/TGT2
            by_pusk = y6 + 180
            if bx1 <= event.x <= bx1 + 60 and by_pusk <= event.y <= by_pusk + 35:
                self.backend.fire_missile(1)
            if bx1 + 70 <= event.x <= bx1 + 130 and by_pusk <= event.y <= by_pusk + 35:
                self.backend.fire_missile(2)

    def _tick(self):
        if not self._running:
            return
        t = time.time()
        dt = t - self.last_t
        self.last_t = t
        self.backend.update(dt)
        self._sweep = (self._sweep + 200 * dt) % 360
        self._sync_backend()
        self._draw()
        self._anim_id = self.after(50, self._tick)

    def _sync_backend(self):
        tgts = []
        for i, t in enumerate(self.backend.targets):
            tgts.append({
                "n": i+1, "id": f"T{t.id:03d}", "ob": "111", "pri": "Чужой",
                "typ": t.type_name, "cls": "Опасн", "nd": t.distance/1000.0,
                "pl": 0.0, "az": t.azimuth, "oh": t.altitude/1000.0,
                "kp": t.p_param/1000.0, "spd": t.speed, "xr": "Аэро",
                "sp": "Авт", "t": f"{t.time_to_impact:.1f}"
            })
        self._d["tgts"] = tgts
        
        rockets = {}
        for i in range(self.backend.missiles_left):
            rockets[f"P{i+1}"] = "ok"
        for i in range(self.backend.missiles_right):
            rockets[f"P{i+7}"] = "ok"
        self._d["rockets"] = rockets

    def _draw(self):
        c = self._cv
        W = c.winfo_width()
        H = c.winfo_height()
        c.delete("all")
        if W < 200 or H < 150:
            return

        # Esasy ölçegler
        hdr_h = max(24, int(H * L["header_h"]))

        left_w = int(W * L["left_w"])
        right_w = int(W * L["right_w"])
        center_w = W - left_w - right_w

        body_h = H - hdr_h
        tbl_tab_h = max(20, int(H * L["table_tab_h"]))
        tbl_h = max(50, int(H * L["table_h"]))
        bottom_h = tbl_tab_h + tbl_h

        sect2_h = int(body_h * 0.54)
        sect3_h = body_h - sect2_h - bottom_h

        sect6_h = int(body_h * 0.62)
        sect7_h = body_h - sect6_h

        # Koordinatlar
        x0 = 0; x1 = left_w; x2 = left_w + center_w; x3 = W
        y0 = 0; y1 = hdr_h
        y2 = y1 + sect2_h   # Bölüm 2 soňy
        y3 = y2 + sect3_h   # Bölüm 3 soňy
        y4 = y3 + tbl_tab_h # Tab bar soňy
        y5 = H               # Tablisa soňy

        y6 = y1 + sect6_h   # Bölüm 6 soňy (sag)
        y7 = H               # Bölüm 7 soňy

        # === FON ===
        c.create_rectangle(0, 0, W, H, fill=UP["bg"], outline="")

        # === 1) HEADER ===
        self._draw_header(c, 0, 0, W, hdr_h)

        # === 2) ÇEP ÝOKARKY ===
        self._draw_sect2(c, x0, y1, x1, y2)

        # === 3) ÇEP AŞAKY — Habarlar ===
        self._draw_sect3(c, x0, y2, x1, y3)

        # === 5) RADAR ===
        self._draw_radar(c, x1, y1, x2, y3)

        # === Table tabs ===
        self._draw_table_tabs(c, x0, y3, x2, y4)

        # === 4) TABLISA ===
        self._draw_table(c, x0, y4, x2, y5)

        # === 6) SAG ÝOKARKY ===
        self._draw_sect6(c, x2, y1, x3, y6)

        # === 7) SAG AŞAKY ===
        self._draw_sect7(c, x2, y6, x3, y7)

    # ─────────────────────────────────────────────────────
    # 1) HEADER
    # ─────────────────────────────────────────────────────
    def _draw_header(self, c, x0, y0, x1, y1):
        h = y1 - y0
        w = x1 - x0
        c.create_rectangle(x0, y0, x1, y1, fill=UP["bg_header"], outline="")
        c.create_line(x0, y1, x1, y1, fill=UP["b_green"], width=1)

        # Menýu düwmeleri
        btns = ["Уст ТП▼", "УстПарам▼", "УстИнд▼", "УстРеж▼", "Запись данных▼"]
        bx = x0 + 6
        for idx, btn_text in enumerate(btns):
            tw = len(btn_text) * 7 + 14
            cy = y0 + h // 2
            # Reňkli highlight — 3-nji düwme (УстИнд) gyzyl
            btn_bg = UP["bg_button"]
            btn_border = UP["b_green"]
            if idx == 2:
                btn_bg = "#3A1818"
                btn_border = "#702020"
            c.create_rectangle(bx, y0 + 3, bx + tw, y1 - 3,
                             fill=btn_bg, outline=btn_border)
            c.create_text(bx + tw // 2, cy, text=btn_text,
                         fill=UP["t_header"], font=("Consolas", 8))
            bx += tw + 4

        # Ortadaky maglumatlar
        mid_x = x0 + w * 0.38
        mid_text = "№ маш: 1    ID БМ : ВедуБМ   РежРабот : БД-БР"
        c.create_text(mid_x, y0 + h // 2, text=mid_text,
                     fill=UP["t_green2"], font=("Consolas", 8), anchor="w")

        # Sene / wagt — ýaşyl fon bilen
        now = datetime.now().strftime("%H:%M:%S")
        dt_x = x0 + w * 0.68
        c.create_rectangle(dt_x, y0 + 3, dt_x + 130, y1 - 3,
                         fill="#306018", outline="")
        c.create_text(dt_x + 4, y0 + h // 2, text=f"0024/09/09  {now}",
                     fill=UP["t_green"], font=("Consolas", 8, "bold"), anchor="w")

        # Sag tarap parametrler
        r_text = "Аз   40°  ЛПУ   27.7°  ППУ    Пушка    0.0°"
        c.create_text(x1 - 8, y0 + h // 2, text=r_text,
                     fill=UP["t_yellow"], font=("Consolas", 7), anchor="e")

    # ─────────────────────────────────────────────────────
    # 2) ÇEP ÝOKARKY — Sazlamalar + AZ2
    # ─────────────────────────────────────────────────────
    def _draw_sect2(self, c, x0, y0, x1, y1):
        w = x1 - x0
        h = y1 - y0
        # Çarçywa
        c.create_rectangle(x0 + 1, y0 + 1, x1 - 1, y1 - 1,
                         fill=UP["bg_panel"], outline=UP["b_green"])

        # Tab bar — edil suratdaky ýaly 8 tab
        tabs = ["Маш", "БМ2", "БМ3", "БМ4", "БМ5", "БМ6", "Внш", "Сосед"]
        tw = (w - 14) // len(tabs)
        ty = y0 + 5
        for i, t in enumerate(tabs):
            tx = x0 + 6 + i * tw
            bg = UP["bg_tab_on"] if i == 0 else UP["bg_tab_off"]
            fg = UP["t_green"] if i == 0 else UP["t_dim"]
            c.create_rectangle(tx, ty, tx + tw - 2, ty + 16,
                             fill=bg, outline=UP["b_green"])
            c.create_text(tx + tw // 2, ty + 8, text=t,
                         fill=fg, font=("Consolas", 7))

        # ═══ Sazlamalar bölümi ═══
        sy = y0 + 28
        lx = x0 + 10

        # 3 sütün sözbaşylary — edil suratdaky ýaly
        col1_x = lx
        col2_x = x0 + w * 0.38
        col3_x = x0 + w * 0.58
        col2_w = 70
        col3_w = 70

        c.create_text(col1_x, sy, text="Íаименовани", fill=UP["t_white"],
                     anchor="w", font=("Consolas", 7, "bold"))
        c.create_text(col2_x, sy, text="Сост", fill=UP["t_white"],
                     anchor="w", font=("Consolas", 7, "bold"))
        c.create_text(col3_x, sy, text="БекУпр", fill=UP["t_white"],
                     anchor="w", font=("Consolas", 7, "bold"))

        # Sazlama satyrlar — dropdown-lar bilen
        rows = [
            ("Степ БГ:", "Уров 2", "Один"),
            ("РежРабот:", "БР", "БР"),
            ("Изл РЛСО:", "Нeэф", "Излуч"),
            ("РежОбна:", "ПолВП", "ПОЛАВП"),
            ("Є РЛСО :", "0°", "5→5"),
            ("Изл РЛСН:", "Излучение", "Излуч"),
            ("Реж РЛСН :", "Нeэф", "ВнешНав"),
            ("Радиолз :", "Молч", ""),
        ]

        sy += 15
        for label, val, rval in rows:
            c.create_text(col1_x, sy, text=label, fill=UP["t_green2"],
                         anchor="w", font=("Consolas", 7))
            # Dropdown boks - col2
            c.create_rectangle(col2_x, sy - 7, col2_x + col2_w, sy + 7,
                             fill=UP["bg_dropdown"], outline=UP["b_green"])
            c.create_text(col2_x + 3, sy, text=val, fill=UP["t_green"],
                         anchor="w", font=("Consolas", 7))
            c.create_text(col2_x + col2_w - 8, sy, text="▼", fill=UP["t_dim"],
                         font=("Consolas", 5))

            # Speciallar — ПолВП goýy fon
            if val == "ПолВП":
                c.create_rectangle(col2_x + 1, sy - 6, col2_x + col2_w - 1, sy + 6,
                                 fill="#1A4020", outline="")
                c.create_text(col2_x + 3, sy, text=val, fill=UP["t_green"],
                             anchor="w", font=("Consolas", 7))
                c.create_text(col2_x + col2_w - 8, sy, text="▼", fill=UP["t_dim"],
                             font=("Consolas", 5))

            # Sag dropdown — col3
            if rval:
                c.create_rectangle(col3_x, sy - 7, col3_x + col3_w, sy + 7,
                                 fill=UP["bg_dropdown"], outline=UP["b_green"])
                c.create_text(col3_x + 3, sy, text=rval, fill=UP["t_green"],
                             anchor="w", font=("Consolas", 7))
                c.create_text(col3_x + col3_w - 8, sy, text="▼", fill=UP["t_dim"],
                             font=("Consolas", 5))
            sy += 16

        # Подт düwmesi — sag ýokarky burçda
        btn_x = x1 - 60
        btn_y = y0 + 60
        c.create_rectangle(btn_x, btn_y, btn_x + 45, btn_y + 20,
                         fill=UP["bg_button"], outline=UP["b_bright"])
        c.create_text(btn_x + 22, btn_y + 10, text="Подт",
                     fill=UP["t_green"], font=("Consolas", 8, "bold"))

        # ═══════════════════════════════════════════════════
        # AZ2 blogy — edil suratdaky ýaly ýerleşiş
        # ═══════════════════════════════════════════════════
        az_y = sy + 8
        c.create_line(x0 + 6, az_y - 3, x1 - 6, az_y - 3, fill=UP["b_green"])

        # Sol çep — AZ2 uly ýazgy we san
        c.create_text(lx, az_y + 6, text="AZ2", fill=UP["t_white"],
                     anchor="w", font=("Consolas", 18, "bold"))
        c.create_text(lx + 6, az_y + 30, text="2", fill=UP["t_white"],
                     anchor="w", font=("Consolas", 16, "bold"))

        # Maşyn düwmeleri — 3x2 grid (edil suratdaky ýaly)
        m_labels = [["Маш", "БМ2"], ["БМ4", "БМ3"], ["БМ5", "БМ6"]]
        mx = lx + 52
        for row_i, row in enumerate(m_labels):
            for col_i, ml in enumerate(row):
                mmx = mx + col_i * 42
                mmy = az_y + row_i * 17
                c.create_rectangle(mmx, mmy - 1, mmx + 38, mmy + 13,
                                 fill=UP["bg_button"], outline=UP["b_green"])
                c.create_text(mmx + 19, mmy + 6, text=ml,
                             fill=UP["t_green3"], font=("Consolas", 7))

        # ═══ Ortaky — РезРаспр maglumatlary ═══
        dx = x0 + w * 0.48
        c.create_text(dx, az_y, text="РезРаспр", fill=UP["t_green3"],
                     anchor="w", font=("Consolas", 7, "bold"))

        params = [
            "R 11.68km     H 5.000km",
            "B 50.00°      V 10.0m/s",
            "E 25.34°      P 0.000km",
        ]
        for i, p in enumerate(params):
            c.create_text(dx, az_y + 14 + i * 13, text=p, fill=UP["t_green"],
                         anchor="w", font=("Consolas", 7))

        # ═══ Sag ujy — Görnüş maglumatlary ═══
        vx = x1 - 58
        v_items = ["Вертолет", "Низ", "Стрель", "Переклат", "Распр"]
        for i, v in enumerate(v_items):
            c.create_text(vx, az_y + i * 13, text=v, fill=UP["t_yellow"],
                         anchor="w", font=("Consolas", 7))

        # ═══ Progress bar — edil suratdaky ýaly ═══
        bar_y = az_y + 68
        bar_x0 = x0 + 10
        bar_x1 = x1 - 10
        c.create_rectangle(bar_x0, bar_y, bar_x1, bar_y + 16,
                         fill=UP["bar_bg"], outline=UP["b_green"])
        # Ýaşyl dolma
        fill_w = int((bar_x1 - bar_x0 - 2) * 0.62)
        c.create_rectangle(bar_x0 + 1, bar_y + 1, bar_x0 + 1 + fill_w, bar_y + 15,
                         fill=UP["bar_green"], outline="")
        # Çyzgyjyklar (vertikal)
        for bx in range(bar_x0 + 14, bar_x0 + fill_w, 10):
            c.create_line(bx, bar_y + 2, bx, bar_y + 14, fill=UP["t_green4"], width=1)

    # ─────────────────────────────────────────────────────
    # 3) ÇEP AŞAKY — Habarlar žurnaly
    # ─────────────────────────────────────────────────────
    def _draw_sect3(self, c, x0, y0, x1, y1):
        w = x1 - x0
        h = y1 - y0
        c.create_rectangle(x0 + 1, y0, x1 - 1, y1 - 1,
                         fill=UP["bg_panel"], outline=UP["b_green"])

        # Tab bar — edil suratdaky ýaly 6 tab
        tabs = ["УказИнф", "сообщения", "Внеш ЦЦ", "Отс сект", "Эфф стр", "Проос"]
        tw = (w - 14) // len(tabs)
        for i, t in enumerate(tabs):
            tx = x0 + 6 + i * tw
            bg = UP["bg_tab_on"] if i == 0 else UP["bg_tab_off"]
            fg = UP["t_green"] if i == 0 else UP["t_dim"]
            c.create_rectangle(tx, y0 + 3, tx + tw - 2, y0 + 19,
                             fill=bg, outline=UP["b_green"])
            c.create_text(tx + tw // 2, y0 + 11, text=t,
                         fill=fg, font=("Consolas", 7))

        # Habar satyrlary
        my = y0 + 26
        for ts, msg in self._d["msgs"]:
            if my + 14 > y1 - 26:
                break
            c.create_text(x0 + 10, my, text=f"{ts}:", fill=UP["t_green3"],
                         anchor="w", font=("Consolas", 8))
            c.create_text(x0 + 80, my, text=msg, fill=UP["t_green"],
                         anchor="w", font=("Consolas", 8))
            my += 16

        # Aşaky düwme — "Информация о журнале"
        btn_t = "Информация о журнале"
        bw = len(btn_t) * 7 + 16
        bx = x1 - bw - 8
        by = y1 - 22
        c.create_rectangle(bx, by, bx + bw, by + 18,
                         fill=UP["bg_button"], outline=UP["b_green"])
        c.create_text(bx + bw // 2, by + 9, text=btn_t,
                     fill=UP["t_green3"], font=("Consolas", 7))

    # ─────────────────────────────────────────────────────
    # 5) RADAR EKRANY
    # ─────────────────────────────────────────────────────
    def _draw_radar(self, c, x0, y0, x1, y1):
        w = x1 - x0
        h = y1 - y0
        c.create_rectangle(x0, y0, x1, y1, fill=UP["radar_bg"], outline=UP["b_green"])

        cx = x0 + w // 2
        cy = y0 + h // 2 - 10
        R = min(w, h) * 0.40

        # ── Halka ──
        ring_km = [5, 10, 15, 20, 25, 30]
        for i, km in enumerate(ring_km):
            r = R * (i + 1) / len(ring_km)
            c.create_oval(cx - r, cy - r, cx + r, cy + r,
                         outline=UP["radar_ring"], width=1)
            # KM belgisi (diňe sag tarapda)
            c.create_text(cx + r + 3, cy + 3, text=str(km),
                         fill=UP["radar_text"], font=("Consolas", 6), anchor="w")

        # ── Azimut çyzyklary + sanlar ──
        for deg in range(0, 360, 10):
            rad = math.radians(deg - 90)
            is_major = deg % 30 == 0
            r_start = 0 if is_major else R * 0.94
            x_s = cx + math.cos(rad) * r_start
            y_s = cy + math.sin(rad) * r_start
            x_e = cx + math.cos(rad) * R
            y_e = cy + math.sin(rad) * R
            c.create_line(x_s, y_s, x_e, y_e, fill=UP["radar_ring"], width=1)

            # Sanlar — daşky tegelek
            if deg % 10 == 0:
                tx = cx + math.cos(rad) * (R + 16)
                ty = cy + math.sin(rad) * (R + 16)
                c.create_text(tx, ty, text=str(deg), fill=UP["radar_text"],
                             font=("Consolas", 7))

        # ── Merkez nyşan ──
        c.create_line(cx - 8, cy, cx + 8, cy, fill=UP["radar_cross"], width=1)
        c.create_line(cx, cy - 8, cx, cy + 8, fill=UP["radar_cross"], width=1)

        # ── Sektor (goýy ýaşyl — takmynan 280°-340°) ──
        pts = [(cx, cy)]
        for deg in range(275, 345, 2):
            rad = math.radians(deg - 90)
            pts.append((cx + math.cos(rad) * R * 0.75,
                       cy + math.sin(rad) * R * 0.75))
        pts.append((cx, cy))
        if len(pts) > 4:
            flat = [v for p in pts for v in p]
            c.create_polygon(flat, fill=UP["radar_sector"], outline="", stipple="gray25")

        # ── Nyşanlary we raketalary çyz ──
        for i, tgt in enumerate(self.backend.targets):
            tr = (tgt.distance / self.backend.max_radar_range) * R
            if tr > R: tr = R
            trad = math.radians(tgt.azimuth - 90)
            tx = cx + math.cos(trad) * tr
            ty = cy + math.sin(trad) * tr
            
            s = 6
            c.create_polygon(tx, ty - s, tx - s, ty + s // 2,
                            tx + s, ty + s // 2,
                            fill=UP["radar_target"], outline="")
            
            lbl = f"▲AZ{i+1}"
            if tgt.id == self.backend.tgt1_id: lbl = "▲TGT1"
            elif tgt.id == self.backend.tgt2_id: lbl = "▲TGT2"
            
            c.create_text(tx + 10, ty - 3, text=lbl,
                         fill=UP["radar_target"], anchor="w", font=("Consolas", 8, "bold" if "TGT" in lbl else "normal"))
            
            lr = math.radians(tgt.heading - 90)
            c.create_line(tx, ty, tx + math.cos(lr) * 18, ty + math.sin(lr) * 18,
                         fill=UP["radar_target"], width=1)
                         
        for m in self.backend.missiles:
            if m.state in ["launch", "flight"]:
                tr = (math.sqrt(m.x**2 + m.y**2) / self.backend.max_radar_range) * R
                if tr > R: tr = R
                trad = math.radians(math.degrees(math.atan2(m.x, -m.y)) - 90)
                mx = cx + math.cos(trad) * tr
                my = cy + math.sin(trad) * tr
                c.create_oval(mx-2, my-2, mx+2, my+2, fill="#FF5050", outline="")
                if len(m.trail) > 1:
                    pts = []
                    for tx_c, ty_c in m.trail:
                        tr_c = (math.sqrt(tx_c**2 + ty_c**2) / self.backend.max_radar_range) * R
                        trad_c = math.radians(math.degrees(math.atan2(tx_c, -ty_c)) - 90)
                        pts.extend([cx + math.cos(trad_c)*tr_c, cy + math.sin(trad_c)*tr_c])
                    if len(pts) >= 4:
                        c.create_line(pts, fill="#FF5050", width=1, dash=(2, 2))
                        
        for ex, ey, erad in self.backend.explosions:
            tr = (math.sqrt(ex**2 + ey**2) / self.backend.max_radar_range) * R
            trad = math.radians(math.degrees(math.atan2(ex, -ey)) - 90)
            px = cx + math.cos(trad) * tr
            py = cy + math.sin(trad) * tr
            r_px = (erad / self.backend.max_radar_range) * R
            c.create_oval(px - r_px, py - r_px, px + r_px, py + r_px, outline="#FFAA00", width=2)

        # ── Sweep çyzygy ──
        sw_rad = math.radians(self._sweep - 90)
        sw_x = cx + math.cos(sw_rad) * R
        sw_y = cy + math.sin(sw_rad) * R
        c.create_line(cx, cy, sw_x, sw_y, fill=UP["radar_sweep"], width=1)

        # Sweep trail
        for i in range(1, 25):
            a = self._sweep - i * 1.2
            r = math.radians(a - 90)
            alpha = max(3, 25 - i)
            trail_c = f"#0{alpha:02x}1{min(99, alpha + 10):02x}"
            try:
                c.create_line(cx, cy,
                             cx + math.cos(r) * R, cy + math.sin(r) * R,
                             fill=trail_c, width=1)
            except Exception:
                pass

        # ── Aşaky maglumatlar ──
        info_y = y1 - 68
        left_info = [
            "Курсовой угол : 40.0°",
            "Угол места : 0.0°",
            "УКОВ: 0.0°",
            "С дн : 0.00km/h",
            "Остатон : 0%",
        ]
        for i, line in enumerate(left_info):
            c.create_text(x0 + 14, info_y + i * 12, text=line,
                         fill=UP["t_green3"], anchor="w", font=("Consolas", 7))

        right_info = [
            "Ск В : 0.0m/s",
            "На В : 0.0°",
            "ТемперОС: 18°C",
            "Влажность: 0.0%",
            "Ат Д : 500hpa",
        ]
        for i, line in enumerate(right_info):
            c.create_text(x1 - 14, info_y + i * 12, text=line,
                         fill=UP["t_green3"], anchor="e", font=("Consolas", 7))

    # ─────────────────────────────────────────────────────
    # Table tabs
    # ─────────────────────────────────────────────────────
    def _draw_table_tabs(self, c, x0, y0, x1, y1):
        c.create_rectangle(x0, y0, x1, y1, fill=UP["bg_panel"], outline="")
        c.create_line(x0, y0, x1, y0, fill=UP["b_green"])

        tabs = ["Обь цел", "ЦЦ истоп"]
        for i, t in enumerate(tabs):
            tw = 72
            tx = x0 + 6 + i * (tw + 4)
            bg = UP["bg_tab_on"] if i == 0 else UP["bg_tab_off"]
            fg = UP["t_green"] if i == 0 else UP["t_dim"]
            c.create_rectangle(tx, y0 + 2, tx + tw, y1 - 2,
                             fill=bg, outline=UP["b_green"])
            c.create_text(tx + tw // 2, (y0 + y1) // 2, text=t,
                         fill=fg, font=("Consolas", 7))

    # ─────────────────────────────────────────────────────
    # 4) NYŞANLAR TABLISASY
    # ─────────────────────────────────────────────────────
    def _draw_table(self, c, x0, y0, x1, y1):
        w = x1 - x0
        h = y1 - y0
        c.create_rectangle(x0, y0, x1, y1, fill=UP["bg_dark"], outline=UP["b_green"])

        headers = ["Н угроз▼", "Об и пар", "НП ист", "Принад ЦЦ", "Тип",
                   "СосРаспр", "НЦ", "места\nпушки", "УгАзи", "Отн выс(km)",
                   "Курсовой\nпараметр", "Скор", "Хар", "Сост\nПерекл", "Вр\nобраб"]

        # Sütün giňlikleri — proporsional
        proportions = [7, 6, 5, 7, 7, 7, 5, 6, 5, 7, 8, 5, 4, 5, 6]
        total_p = sum(proportions)
        col_ws = [max(30, int(w * p / total_p)) for p in proportions]
        # Düzediş
        diff = w - sum(col_ws)
        if diff != 0:
            col_ws[-1] += diff

        hdr_h = 26
        row_h = 20

        # Sözbaşylar
        x = x0
        for i, hdr in enumerate(headers):
            cw = col_ws[i]
            c.create_rectangle(x, y0, x + cw, y0 + hdr_h,
                             fill=UP["bg_cell"], outline=UP["b_green"])
            c.create_text(x + cw // 2, y0 + hdr_h // 2, text=hdr,
                         fill=UP["t_green3"], font=("Consolas", 6),
                         width=cw - 4, justify="center")
            x += cw

        # Data rows
        for ri, tgt in enumerate(self._d["tgts"]):
            ry = y0 + hdr_h + ri * row_h
            if ry + row_h > y1:
                break
            row_bg = UP["bg_cell"] if ri % 2 == 0 else UP["bg_cell_alt"]

            vals = [
                str(tgt["n"]), tgt["id"], tgt["ob"], tgt["pri"],
                tgt["typ"], tgt["cls"], f"{tgt['nd']:.2f}",
                f"{tgt['pl']:.2f}", f"{tgt['az']:.2f}", f"{tgt['oh']:.2f}",
                f"{tgt['kp']:.2f}", f"{tgt['spd']:.2f}", tgt["xr"],
                tgt["sp"], tgt["t"]
            ]

            x = x0
            for i, val in enumerate(vals):
                cw = col_ws[i]
                c.create_rectangle(x, ry, x + cw, ry + row_h,
                                 fill=row_bg, outline=UP["b_green"])
                fg = UP["t_yellow"] if i == len(vals) - 1 else UP["t_green"]
                # AZ2 satyryndaky ýörite reňk (2-nji satyr, ID sütüni)
                if ri == 1 and i == 1:
                    fg = UP["t_red"]
                c.create_text(x + cw // 2, ry + row_h // 2, text=val,
                             fill=fg, font=("Consolas", 7))
                x += cw

    # ─────────────────────────────────────────────────────────────────────
    # 6) SAG ÝOKARKY — Tgt1, Tgt2 — EDIL SURATDAKY ÝALY 1000% MEŇZEŞ
    # ─────────────────────────────────────────────────────────────────────
    def _draw_sect6(self, c, x0, y0, x1, y1):
        w = x1 - x0
        h = y1 - y0
        c.create_rectangle(x0, y0, x1, y1, fill=UP["bg_panel"], outline=UP["b_green"])

        # ═══ Tab bar — edil suratdaky ýaly ═══
        tabs = ["Маш", "БМ2", "БМ3", "БМ4", "БМ5", "БМ6"]
        tw = (w - 12) // len(tabs)
        for i, t in enumerate(tabs):
            tx = x0 + 5 + i * tw
            bg = UP["bg_tab_on"] if i == 0 else UP["bg_tab_off"]
            fg = UP["t_green"] if i == 0 else UP["t_dim"]
            c.create_rectangle(tx, y0 + 3, tx + tw - 2, y0 + 19,
                             fill=bg, outline=UP["b_green"])
            c.create_text(tx + tw // 2, y0 + 11, text=t,
                         fill=fg, font=("Consolas", 6))

        # Tgt1 we Tgt2 kartalary — edil suratdaky ýaly
        card_start_y = y0 + 24
        card_area_h = h - 28  # tab-dan soňky boş ýer
        card_h = card_area_h // 2 - 2  # 2 karta

        t1 = self.backend.get_tgt1_data()
        t2 = self.backend.get_tgt2_data()

        def draw_card(t_data, lbl, num, y_offset):
            if t_data:
                self._draw_tgt_card_v2(c, x0, y_offset, x1, y_offset + card_h,
                               lbl, num,
                               r=t_data.distance/1000, hh=t_data.altitude/1000, 
                               b=t_data.azimuth, p=t_data.p_param/1000, e=0.0, v=t_data.speed,
                               typ=t_data.type_name, st="Готов" if self.backend.check_launch_allowed(t_data) else "Непуск", 
                               pl="P1:", brp=f"БрПосл{num}", nr="Опозн", toch="3 точки",
                               t1="T1:0.0s", t2=f"T2:{t_data.time_to_impact:.1f}s", er=f"ER:{t_data.distance/1000:.1f}km")
            else:
                self._draw_tgt_card_v2(c, x0, y_offset, x1, y_offset + card_h,
                               lbl, num,
                               r=0, hh=0, b=0, p=0, e=0, v=0,
                               typ="-", st="Нет", pl="-",
                               brp="-", nr="-", toch="-",
                               t1="-", t2="-", er="-")

        draw_card(t1, "Tgt1", 1, card_start_y)
        draw_card(t2, "Tgt2", 2, card_start_y + card_h + 4)

    def _draw_tgt_card_v2(self, c, x0, y0, x1, y1, label, num,
                          r, hh, b, p, e, v, typ, st, pl,
                          brp, nr, toch, t1, t2, er):
        """
        Nyşan kartasyny edil suratdaky ýaly çyzýar.
        Suratda görünýän layout:
        ┌─────────────────────────────────────────────────────────┐
        │  Tgt1  [1]  │  R:9.28km    H:4.660km  │ Вертолет Непуск│
        │             │  B:0.00°     P:0.00km    │    P1:         │
        │             │  E:30.12°    V:17.32m/s  │                │
        ├─────────────┼──────────────────────────┼────────────────┤
        │ БрПосл1     │ Нераст    3 точки        │ T1:0.0s       │
        │             │                          │ T2:332.9s      │
        │             │                          │ ER:9.1km       │
        │  [sary bar] │    [sary bar]            │  [sary bar]    │
        └─────────────┴──────────────────────────┴────────────────┘
        """
        w = x1 - x0
        h = y1 - y0
        pad = 4  # çep/sag padding

        # Daşky çarçywa
        c.create_rectangle(x0 + pad, y0, x1 - pad, y1,
                         fill=UP["bg_cell"], outline=UP["b_green"])

        # ═══ Içki ýerleşiş: 3 sütün ═══
        # Sol sütün: ~25% — Tgt label + num + BrPosl
        # Orta sütün: ~45% — R,H,B,P,E,V + Нераст/3точки
        # Sag sütün: ~30% — Вертолет/Непуск/P1: + T1/T2/ER

        col1_x = x0 + pad + 6   # Sol sütün başy
        col1_w = int(w * 0.22)
        col2_x = col1_x + col1_w  # Orta sütün başy
        col2_w = int(w * 0.45)
        col3_x = col2_x + col2_w  # Sag sütün başy

        # Vertikal bölüji çyzyklar
        c.create_line(col2_x, y0 + 2, col2_x, y1 - 2, fill=UP["b_green"])
        c.create_line(col3_x, y0 + 2, col3_x, y1 - 2, fill=UP["b_green"])

        # Gorizontal bölüji çyzyk — ýokarky we aşaky ýarymlar
        mid_y = y0 + int(h * 0.48)
        c.create_line(x0 + pad + 2, mid_y, x1 - pad - 2, mid_y, fill=UP["b_green"])

        # ═══════════════════════════════════════
        # ÝOKARKY ÝARYM
        # ═══════════════════════════════════════

        # ── Sol sütün — Tgt label + number ──
        row1_y = y0 + 10
        c.create_text(col1_x, row1_y, text=label, fill=UP["t_green"],
                     anchor="w", font=("Consolas", 10, "bold"))

        # San gapjykda [1] ýa-da [2]
        num_box_x = col1_x + 42
        num_box_y = row1_y - 7
        c.create_rectangle(num_box_x, num_box_y, num_box_x + 20, num_box_y + 16,
                         fill=UP["bg_button"], outline=UP["b_green"])
        c.create_text(num_box_x + 10, num_box_y + 8, text=str(num), fill=UP["t_green"],
                     font=("Consolas", 8, "bold"))

        # ── Orta sütün — R, H, B, P, E, V parametrleri ──
        param_x = col2_x + 6
        param_y = y0 + 6
        line_h = int((mid_y - y0 - 6) / 3)

        data_lines = [
            (f"R:{r:.2f}km", f"H:{hh:.3f}km"),
            (f"B:{b:.2f}°", f"P:{p:.2f}km"),
            (f"E:{e:.2f}°", f"V:{v:.2f}m/s"),
        ]
        for i, (left_val, right_val) in enumerate(data_lines):
            ly = param_y + i * line_h + 6
            c.create_text(param_x, ly, text=left_val, fill=UP["t_green"],
                         anchor="w", font=("Consolas", 7))
            c.create_text(param_x + col2_w // 2 + 4, ly, text=right_val,
                         fill=UP["t_green"], anchor="w", font=("Consolas", 7))

        # ── Sag sütün — Görnüş + ýagdaý ──
        typ_x = col3_x + 6
        c.create_text(typ_x, y0 + 10, text=typ, fill=UP["t_yellow"],
                     anchor="w", font=("Consolas", 7))
        c.create_text(typ_x, y0 + 22, text=st, fill=UP["t_amber"],
                     anchor="w", font=("Consolas", 7))
        c.create_text(typ_x, y0 + 34, text=pl, fill=UP["t_green3"],
                     anchor="w", font=("Consolas", 7))

        # ═══════════════════════════════════════
        # AŞAKY ÝARYM
        # ═══════════════════════════════════════
        bot_y = mid_y + 4

        # ── Sol sütün — BrPosl ──
        c.create_text(col1_x, bot_y + 4, text=brp, fill=UP["t_green3"],
                     anchor="w", font=("Consolas", 7))

        # ── Orta sütün — Нераст + 3 точки ──
        c.create_text(col2_x + 6, bot_y + 4, text=nr, fill=UP["t_yellow"],
                     anchor="w", font=("Consolas", 7))
        c.create_text(col2_x + 6 + col2_w // 2, bot_y + 4, text=toch,
                     fill=UP["t_green3"], anchor="w", font=("Consolas", 7))

        # ── Sag sütün — T1, T2, ER ──
        c.create_text(col3_x + 6, bot_y + 4, text=t1, fill=UP["t_green"],
                     anchor="w", font=("Consolas", 7))
        c.create_text(col3_x + 6, bot_y + 17, text=t2, fill=UP["t_green"],
                     anchor="w", font=("Consolas", 7))
        c.create_text(col3_x + 6, bot_y + 30, text=er, fill=UP["t_green"],
                     anchor="w", font=("Consolas", 7))

        # ═══ Sary indikator bar-lar — aşakda ═══
        # Suratda her sütüniň aşagynda sary bar-lar bar
        bar_h = 7
        bar_gap = 3
        bar_bottom = y1 - 6

        # Her sütünde 3-4 bar (edil suratdaky ýaly)
        # Sol sütün bar-lar
        for i in range(3):
            by = bar_bottom - (3 - i) * (bar_h + bar_gap)
            bx0 = col1_x
            bx1 = col2_x - 6
            c.create_rectangle(bx0, by, bx1, by + bar_h,
                             fill=UP["bar_yellow"], outline=UP["b_dark"])

        # Orta sütün bar-lar
        for i in range(3):
            by = bar_bottom - (3 - i) * (bar_h + bar_gap)
            bx0 = col2_x + 4
            bx1 = col3_x - 4
            c.create_rectangle(bx0, by, bx1, by + bar_h,
                             fill=UP["bar_yellow"], outline=UP["b_dark"])

        # Sag sütün bar-lar
        for i in range(3):
            by = bar_bottom - (3 - i) * (bar_h + bar_gap)
            bx0 = col3_x + 4
            bx1 = x1 - pad - 6
            c.create_rectangle(bx0, by, bx1, by + bar_h,
                             fill=UP["bar_yellow"], outline=UP["b_dark"])

        # ─────────────────────────────────────────────────────
        # 7) SAG AŞAKY — LPU/PPU
        # ─────────────────────────────────────────────────────
    def _draw_sect7(self, c, x0, y0, x1, y1):
        w = x1 - x0
        h = y1 - y0
        c.create_rectangle(x0+1, y0+1, x1-1, y1-1, fill=UP["bg_panel"], outline=UP["b_green"])
        # Buttons logic
        def draw_btn(bx, by, bw, bh, text, active):
            bg = UP["bg_button_hi"] if active else UP["bg_button"]
            fg = UP["t_white"] if active else UP["t_dim"]
            c.create_rectangle(bx, by, bx+bw, by+bh, fill=bg, outline=UP["b_green"])
            c.create_text(bx+bw//2, by+bh//2, text=text, fill=fg, font=("Consolas", 8))

        bx1, by1 = x0 + 10, y0 + 40
        draw_btn(bx1, by1, 60, 25, "Боев вкл", self.backend.state["boev_vkl"])
        draw_btn(bx1+70, by1, 60, 25, "БД", self.backend.state["bd"])
        
        by_rlso = by1 + 50
        draw_btn(bx1, by_rlso, 60, 25, "РЛСО вкл", self.backend.state["rlso"])
        draw_btn(bx1+70, by_rlso, 60, 25, "РЛСН вкл", self.backend.state["rlsn"])

        by_podg = by_rlso + 50
        draw_btn(bx1, by_podg, 60, 25, "Подг ЛПУ", self.backend.state["lpu_podg"])
        draw_btn(bx1+70, by_podg, 60, 25, "Подг ППУ", self.backend.state["ppu_podg"])

        by_pusk = by_podg + 40
        c.create_rectangle(bx1, by_pusk, bx1+60, by_pusk+35, fill="#802020", outline="#FF4040")
        c.create_text(bx1+30, by_pusk+17, text="ПУСК\nTGT1", fill="#FFF", font=("Consolas", 8, "bold"), justify=tk.CENTER)
        
        c.create_rectangle(bx1+70, by_pusk, bx1+130, by_pusk+35, fill="#802020", outline="#FF4040")
        c.create_text(bx1+100, by_pusk+17, text="ПУСК\nTGT2", fill="#FFF", font=("Consolas", 8, "bold"), justify=tk.CENTER)
        
        # Ammo
        c.create_text(x0+150, by1, text=f"ЛПУ: {self.backend.missiles_left}", fill=UP["t_green"], anchor="w", font=("Consolas", 8))
        c.create_text(x0+150, by1+15, text=f"ППУ: {self.backend.missiles_right}", fill=UP["t_green"], anchor="w", font=("Consolas", 8))

        # Tab bar — edil suratdaky ýaly 5 tab
        tabs = ["Сос обор", "Сост ракеты", "ПараСтрел", "ЗЗС", "Заражение"]
        tw = (w - 12) // len(tabs)
        for i, t in enumerate(tabs):
            tx = x0 + 5 + i * tw
            bg = UP["bg_tab_on"] if i == 1 else UP["bg_tab_off"]
            fg = UP["t_green"] if i == 1 else UP["t_dim"]
            c.create_rectangle(tx, y0 + 3, tx + tw - 2, y0 + 18,
                             fill=bg, outline=UP["b_green"])
            c.create_text(tx + tw // 2, y0 + 10, text=t,
                         fill=fg, font=("Consolas", 5 if len(t) > 8 else 6))

        # LPU | PPU sözbaşylary — edil suratdaky ýaly
        mid_x = x0 + w // 2
        hdr_y = y0 + 25

        c.create_text(x0 + w // 4, hdr_y, text="ЛПУ", fill=UP["t_green"],
                     font=("Consolas", 9, "bold"))
        c.create_text(x0 + w * 3 // 4, hdr_y, text="ГПУ", fill=UP["t_green"],
                     font=("Consolas", 9, "bold"))

        # Arrows — « we »
        c.create_text(x0 + 8, hdr_y, text="«", fill=UP["t_green3"],
                     font=("Consolas", 12, "bold"))
        c.create_text(mid_x - 8, hdr_y, text="»", fill=UP["t_green3"],
                     anchor="e", font=("Consolas", 12, "bold"))

        # Separator vertikal çyzyk
        c.create_line(mid_x, y0 + 20, mid_x, y1 - 4, fill=UP["b_green"])

        # ═══ Raketalar — edil suratdaky ýaly 2x3 grid ═══
        lpu = [("P 1", 0, 0), ("P 4", 1, 0),
               ("P 2", 0, 1), ("P 5", 1, 1),
               ("P 3", 0, 2), ("P 6", 1, 2)]

        ppu = [("P 7", 0, 0), ("P 10", 1, 0),
               ("P 8", 0, 1), ("P 11", 1, 1),
               ("P 9", 0, 2), ("P 12", 1, 2)]

        avail_w = (w // 2 - 20)
        rw = avail_w // 2 - 4
        avail_h = h - 42
        rh = avail_h // 3 - 4

        # LPU raketalar
        for label, col, row in lpu:
            rx = x0 + 8 + col * (rw + 6)
            ry = y0 + 36 + row * (rh + 4)
            key = label.replace(" ", "")
            status = self._d["rockets"].get(key, "off")

            if status == "ok":
                fill = UP["bg_button"]
                ind = UP["ind_green"]
            elif status == "warn":
                fill = UP["bg_cell"]
                ind = UP["ind_yellow"]
            else:
                fill = UP["bg_dark"]
                ind = UP["ind_gray"]

            c.create_rectangle(rx, ry, rx + rw, ry + rh,
                             fill=fill, outline=UP["b_green"])
            c.create_text(rx + 8, ry + rh // 2, text=label, fill=UP["t_white"],
                         anchor="w", font=("Consolas", 8, "bold"))

            # Indikator — sag tarapda tegelek
            ix = rx + rw - 14
            iy = ry + rh // 2
            c.create_oval(ix - 6, iy - 6, ix + 6, iy + 6,
                         fill=ind, outline=UP["b_green"])

        # PPU (ГПУ) raketalar
        for label, col, row in ppu:
            rx = mid_x + 8 + col * (rw + 6)
            ry = y0 + 36 + row * (rh + 4)

            c.create_rectangle(rx, ry, rx + rw, ry + rh,
                             fill=UP["bg_dark"], outline=UP["b_green"])
            c.create_text(rx + 8, ry + rh // 2, text=label, fill=UP["t_white"],
                         anchor="w", font=("Consolas", 8, "bold"))

            ix = rx + rw - 14
            iy = ry + rh // 2
            c.create_oval(ix - 6, iy - 6, ix + 6, iy + 6,
                         fill=UP["ind_gray"], outline=UP["b_green"])

        # ═══════════════════════════════════════════════════════
    def destroy(self):
        self._running = False
        if self._anim_id:
            self.after_cancel(self._anim_id)
        super().destroy()


# ═══════════════════════════════════════════════════════════
# Daşarky interfeýs — main_window-dan çagyrmak üçin
# ═══════════════════════════════════════════════════════════
class UprPanel(tk.Frame):
    """Wrapper — sidebar-dan basylsa aýratyn penjire açýar."""
    def __init__(self, parent, lang="tm", **kwargs):
        super().__init__(parent, bg="#011E10", **kwargs)
        self.lang = lang
        self._win = None
        self._show_splash()

    def _show_splash(self):
        """Esasy penjirä açylandygyny habar berýär we awtomatik açýar."""
        # Awtomatik açmak
        self.after(100, self._open_panel)

        # Mazmun sahypasy
        center = tk.Frame(self, bg="#011E10")
        center.place(relx=0.5, rely=0.4, anchor="center")

        tk.Label(center, text="🎮", font=("Segoe UI Emoji", 56),
                bg="#011E10").pack(pady=(0, 10))
        tk.Label(center, text="DOLANDYRYŞ PANELI" if self.lang == "tm" else "ПАНЕЛЬ УПРАВЛЕНИЯ",
                font=("Consolas", 22, "bold"), fg="#00FF41", bg="#011E10").pack()
        tk.Label(center, text="Aýratyn penjirde açyldy" if self.lang == "tm" else "Открыто в отдельном окне",
                font=("Consolas", 12), fg="#50A868", bg="#011E10").pack(pady=(8, 20))

        # Gaýtadan açmak düwmesi
        btn = tk.Label(center, text="▶  Täzeden aç" if self.lang == "tm" else "▶  Открыть снова",
                      font=("Consolas", 12, "bold"), fg="#011E10", bg="#00FF41",
                      cursor="hand2", padx=24, pady=8)
        btn.pack(pady=10)
        btn.bind("<Button-1>", lambda e: self._open_panel())
        btn.bind("<Enter>", lambda e: btn.config(bg="#30D060"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#00FF41"))

    def _open_panel(self):
        """Aýratyn penjire açýar."""
        if self._win and self._win.winfo_exists():
            self._win.lift()
            self._win.focus_force()
            return
        root = self.winfo_toplevel()
        self._win = _open_upravleniye_window(root, self.lang)
