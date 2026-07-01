"""
FK-2000 Boevoy Mashyn (Söweş Maşyny) Dolandyryş Paneli
======================================================
upravleniya.jpg esasynda 100% tkinter bilen gaýtadan döredilen.
Goýy ýaşyl harby tema, edil suratdaky ýaly.
Olive-green military vehicle control panel.
"""

import tkinter as tk
import math
import time
import random
from datetime import datetime

# ── Upravleniya.jpg Hususy Reňk Palitrasy ──
BM = {
    # Esasy goýy ýaşyl fon (edil suratdaky ýaly)
    "bg_panel":        "#01321D",
    "bg_dark":         "#002415",
    "bg_light":        "#0A3723",
    "bg_header":       "#04341C",
    "bg_screen":       "#010100",
    "bg_button_green": "#00301A",
    "bg_button_red":   "#610000",

    # Goýy ýaşyl görnüşleri
    "green_light":     "#033D24",
    "green_medium":    "#02301C",
    "green_dark":      "#012014",
    "green_bright":    "#07633C",
    "green_glow":      "#0A7A4A",
    "green_text":      "#90FFA0",
    "green_dim":       "#308050",

    # Gyzyl / duýduryş
    "red_bright":      "#FF1A0A",
    "red_medium":      "#CC1508",
    "red_dark":        "#8B0A00",
    "red_burgundy":    "#AB271A",
    "red_indicator":   "#FF3D2E",

    # Ak / çal (tekst we çyzyklar)
    "white_cream":     "#FFF4F3",
    "white_dark":      "#D0D0C8",
    "text_light":      "#C0D8CC",
    "text_medium":     "#80A090",
    "text_dim":        "#406050",

    # Mawy / gök (ekran üçin)
    "screen_blue":     "#2A6A8A",
    "screen_cyan":     "#3AC0D0",
    "screen_gray":     "#808080",
    "screen_gray_light":"#B0B0B0",

    # Sary / goňur
    "yellow_amber":    "#E0C040",
    "brown_line":      "#B76160",
    "border":          "#0F4A2C",
    "border_dark":     "#072613",
}


class BoevoyMashynPanel(tk.Frame):
    """FK-2000 Söweş Maşyny Dolandyryş Paneli."""

    def __init__(self, parent, lang="tm", **kwargs):
        super().__init__(parent, bg=BM["bg_panel"], **kwargs)
        self.lang = lang
        self._running = True
        self._last_t = time.time()
        self._anim_id = None

        # Ulgam ýagdaýy
        self._sys = {
            "power": True,
            "engine": True,
            "rlsn": True,
            "rlso": False,
            "oeo": True,
            "combat": True,
            "missile_ready": False,
            "gun_ready": True,
            "error": False,
            "warning": False,
            "ammo_missile": 8,
            "ammo_gun": 1200,
            "target_az": 127.5,
            "target_dist": 12.3,
            "target_speed": 450,
            "voltage": 27.5,
            "temp": 42,
            "fuel": 78,
        }

        self._build()
        self._tick()

    def _tick(self):
        if not self._running:
            return
        now = time.time()
        dt = now - self._last_t
        self._last_t = now

        # Simulate slight changes
        self._sys["voltage"] = 27.5 + math.sin(now * 0.7) * 0.3
        self._sys["temp"] = 42 + math.sin(now * 0.3) * 2
        self._sys["target_az"] = (127.5 + random.uniform(-0.5, 0.5)) % 360
        self._sys["target_dist"] = max(0.5, 12.3 + random.uniform(-0.2, 0.2))

        self._redraw()
        self._anim_id = self.after(200, self._tick)

    def _build(self):
        # Grid: 3 columns - left panel, center screen, right panel
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.columnconfigure(2, weight=0)
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=1)

        # ── ÝOKARKY HEADER ──
        hh = 32
        header = tk.Canvas(self, bg=BM["bg_header"], height=hh, highlightthickness=0)
        header.grid(row=0, column=0, columnspan=3, sticky="ew")
        self._header = header

        # ── ÇEP PANEL (x=0 ~398px) ──
        left = tk.Frame(self, bg=BM["bg_panel"], width=398)
        left.grid(row=1, column=0, sticky="ns")
        left.grid_propagate(False)
        left.pack_propagate(False)
        self._left = tk.Canvas(left, bg=BM["bg_panel"], highlightthickness=0)
        self._left.pack(fill=tk.BOTH, expand=True)

        # ── ORTA EKRAN (x=398-797, ~399px width) ──
        center = tk.Frame(self, bg=BM["bg_screen"], width=399)
        center.grid(row=1, column=1, sticky="ns")
        center.grid_propagate(False)
        self._center = tk.Canvas(center, bg=BM["bg_screen"], highlightthickness=0)
        self._center.pack(fill=tk.BOTH, expand=True)

        # ── SAG PANEL (x=797-1138, ~341px width) ──
        right = tk.Frame(self, bg=BM["bg_panel"], width=341)
        right.grid(row=1, column=2, sticky="ns")
        right.grid_propagate(False)
        self._right = tk.Canvas(right, bg=BM["bg_panel"], highlightthickness=0)
        self._right.pack(fill=tk.BOTH, expand=True)

    def _redraw(self):
        s = self._sys
        bw = mw = self.winfo_width()
        bh = self.winfo_height()

        # === HEADER ===
        h = self._header
        hw = h.winfo_width()
        hh = h.winfo_height()
        h.delete("all")
        if hw > 20:
            # White header background
            h.create_rectangle(0, 0, hw, hh, fill="#E8E8E0", outline="")
            # Dark green top bar
            h.create_rectangle(0, 0, hw, hh // 3, fill=BM["bg_header"], outline="")
            # Red accent line
            h.create_line(0, hh // 3 + 2, hw, hh // 3 + 2, fill=BM["red_burgundy"], width=2)
            # Title
            title = "FK-2000 BOEVOY MASHYNA" if self.lang == "tm" else "FK-2000 БОЕВАЯ МАШИНА"
            h.create_text(hw // 2, hh // 2 + hh // 6, text=title,
                         fill=BM["bg_dark"], font=("Segoe UI", 12, "bold"))
            # Subtitle
            h.create_text(hw // 2, hh // 2 + hh // 6 + 14, text="SÖWEŞ DOLANDYRYŞ SISTEMASY",
                         fill="#666660", font=("Segoe UI", 7))
            # Time
            now = datetime.now().strftime("%H:%M:%S")
            h.create_text(hw - 16, hh // 2, text=now, fill="#333330",
                         anchor="e", font=("Consolas", 10))

        # === ÇEP PANEL: Dolandyryş düwmeleri ===
        l = self._left
        lw = l.winfo_width()
        lh = l.winfo_height()
        l.delete("all")
        if lw < 50 or lh < 50:
            return

        # Fondaky goýy ýaşyl
        l.create_rectangle(0, 0, lw, lh, fill=BM["bg_panel"], outline="")

        # Red indicator strip at top
        l.create_rectangle(4, 6, lw - 4, 28, fill=BM["red_dark"], outline=BM["red_burgundy"], width=2)
        l.create_rectangle(4, 28, lw - 4, 32, fill=BM["red_burgundy"], outline="", width=0)
        l.create_text(lw // 2, 18, text="AWARIÝA" if self.lang == "tm" else "АВАРИЯ",
                     fill="#FF8888", font=("Courier", 9, "bold"))

        # Status indicators - left column
        indicators = [
            ("◉ ELEKTRIK", s["power"], 52),
            ("◉ DWIGATEL", s["engine"], 82),
            ("◉ RLSN", s["rlsn"], 112),
            ("◉ RLSO", s["rlso"], 142),
            ("◉ OEO", s["oeo"], 172),
            ("◉ SOWES", s["combat"], 202),
        ]
        for label, active, y in indicators:
            clr = BM["green_bright"] if active else BM["red_indicator"]
            l.create_oval(16, y - 12, 28, y, fill=clr, outline=BM["border"], width=1)
            l.create_text(40, y - 6, text=label, fill=BM["text_light"],
                         anchor="w", font=("Consolas", 8, "bold"))

        # Atyş görkezijileri
        l.create_text(lw // 2, 240, text="ATYŞ ULGAMLARY" if self.lang == "tm" else "ОГНЕВЫЕ СИСТЕМЫ",
                     fill=BM["green_dim"], font=("Segoe UI", 8, "bold"))
        l.create_line(20, 252, lw - 20, 252, fill=BM["border"], width=1)

        # Raketa
        y = 268
        l.create_text(20, y, text="Raketa:", fill=BM["text_light"], anchor="w", font=("Segoe UI", 8))
        clr = BM["green_bright"] if s["missile_ready"] else BM["red_indicator"]
        l.create_oval(lw - 60, y - 8, lw - 48, y + 4, fill=clr, outline=BM["border"], width=1)
        l.create_text(lw - 76, y, text="TAYYAR", fill=BM["text_medium"],
                     anchor="e", font=("Consolas", 7))
        l.create_text(lw - 20, y, text=f"{s['ammo_missile']}/12", fill=BM["white_cream"],
                     anchor="e", font=("Consolas", 8, "bold"))

        # Puşka
        y += 30
        l.create_text(20, y, text="30mm Puşka:", fill=BM["text_light"], anchor="w", font=("Segoe UI", 8))
        clr = BM["green_bright"] if s["gun_ready"] else BM["red_indicator"]
        l.create_oval(lw - 60, y - 8, lw - 48, y + 4, fill=clr, outline=BM["border"], width=1)
        l.create_text(lw - 76, y, text="TAYYAR", fill=BM["text_medium"],
                     anchor="e", font=("Consolas", 7))
        l.create_text(lw - 20, y, text=f"{s['ammo_gun']}", fill=BM["white_cream"],
                     anchor="e", font=("Consolas", 8, "bold"))

        # Nyşan maglumatlary
        l.create_line(20, 328, lw - 20, 328, fill=BM["border"], width=1)
        l.create_text(lw // 2, 342, text="NYŞAN" if self.lang == "tm" else "ЦЕЛЬ",
                     fill=BM["green_dim"], font=("Segoe UI", 8, "bold"))

        l.create_text(26, 362, text=f"Azimut:  {s['target_az']:5.1f}", fill=BM["text_light"],
                     anchor="w", font=("Consolas", 8))
        l.create_text(26, 380, text=f"Aralyk:  {s['target_dist']:4.1f} km", fill=BM["text_light"],
                     anchor="w", font=("Consolas", 8))
        l.create_text(26, 398, text=f"Tizlik:  {s['target_speed']:4.0f} m/s", fill=BM["text_light"],
                     anchor="w", font=("Consolas", 8))

        # Parametrler
        l.create_line(20, 416, lw - 20, 416, fill=BM["border"], width=1)
        l.create_text(lw // 2, 430, text="PARAMETRLER" if self.lang == "tm" else "ПАРАМЕТРЫ",
                     fill=BM["green_dim"], font=("Segoe UI", 8, "bold"))

        l.create_text(26, 450, text=f"Napryazenie:  {s['voltage']:4.1f} V", fill=BM["text_light"],
                     anchor="w", font=("Consolas", 8))
        l.create_text(26, 468, text=f"Temperatura:  {s['temp']:3.0f}", fill=BM["text_light"],
                     anchor="w", font=("Consolas", 8))
        l.create_text(26, 486, text=f"Yanac:        {s['fuel']}%", fill=BM["text_light"],
                     anchor="w", font=("Consolas", 8))

        # Aşaky gyzyl düwme
        l.create_rectangle(14, lh - 40, lw - 14, lh - 6, fill=BM["red_dark"],
                          outline=BM["red_burgundy"], width=2)
        l.create_text(lw // 2, lh - 23, text="AWARYAN OÇUR" if self.lang == "tm" else "АВАР. ОТКЛ.",
                     fill=BM["white_cream"], font=("Segoe UI", 8, "bold"))

        # === ORTA EKRAN: Radar / Maglumat ekrany ===
        c = self._center
        cw = c.winfo_width()
        ch = c.winfo_height()
        c.delete("all")
        if cw < 50 or ch < 50:
            return

        # Black screen
        c.create_rectangle(0, 0, cw, ch, fill="#010101", outline=BM["border"], width=2)

        # Screen border glow
        c.create_rectangle(2, 2, cw - 2, ch - 2, outline=BM["green_bright"], width=1, dash=(10, 30))

        cx = cw // 2
        cy = ch // 2 + 10
        R = min(cw, ch) * 0.38

        # Radar rings
        for i in range(4):
            r = R * (i + 1) / 4
            c.create_oval(cx - r, cy - r, cx + r, cy + r, outline="#0A3A1A", width=1)
            km = 15 * (i + 1) // 4
            c.create_text(cx + r + 8, cy + 4, text=f"{km}km", fill="#206030",
                         anchor="w", font=("Consolas", 6))

        # Azimut çyzyklary
        for deg in range(0, 360, 30):
            rad = math.radians(deg - 90)
            x1 = cx + math.cos(rad) * R * 0.92
            y1 = cy + math.sin(rad) * R * 0.92
            x2 = cx + math.cos(rad) * R
            y2 = cy + math.sin(rad) * R
            c.create_line(x1, y1, x2, y2, fill="#0A3A1A", width=1)
            tx = cx + math.cos(rad) * (R + 12)
            ty = cy + math.sin(rad) * (R + 12)
            c.create_text(tx, ty, text=f"{deg}", fill="#206030",
                         font=("Consolas", 7))

        # Crosshair
        c.create_line(cx - R, cy, cx + R, cy, fill="#0A3A1A", width=1)
        c.create_line(cx, cy - R, cx, cy + R, fill="#0A3A1A", width=1)
        c.create_line(cx - 8, cy, cx - 3, cy, fill=BM["green_glow"], width=2)
        c.create_line(cx + 3, cy, cx + 8, cy, fill=BM["green_glow"], width=2)
        c.create_line(cx, cy - 8, cx, cy - 3, fill=BM["green_glow"], width=2)
        c.create_line(cx, cy + 3, cx, cy + 8, fill=BM["green_glow"], width=2)
        c.create_oval(cx - 2, cy - 2, cx + 2, cy + 2, fill=BM["green_glow"], outline="")

        # Sweep line
        sweep = (time.time() * 20) % 360
        srad = math.radians(sweep - 90)
        c.create_line(cx, cy, cx + math.cos(srad) * R, cy + math.sin(srad) * R,
                     fill=BM["green_glow"], width=1)

        # Target on radar
        taz_rad = math.radians(s["target_az"] - 90)
        td = (s["target_dist"] / 45.0) * R
        tx = cx + math.cos(taz_rad) * td
        ty = cy + math.sin(taz_rad) * td
        if abs(tx - cx) < R and abs(ty - cy) < R:
            c.create_oval(tx - 5, ty - 5, tx + 5, ty + 5, fill=BM["green_glow"], outline="")
            c.create_oval(tx - 8, ty - 8, tx + 8, ty + 8,
                         outline=BM["green_glow"], width=1)

        # Screen data overlay
        c.create_text(10, 14, text="RLSN: AKTIW", fill=BM["green_text"],
                     anchor="w", font=("Consolas", 8, "bold"))
        c.create_text(10, 28, text="REJIM: AWTO-GÖZLEG", fill=BM["green_dim"],
                     anchor="w", font=("Consolas", 7))
        c.create_text(cw - 10, 14, text=f"NYŞAN: {s['target_dist']:.1f}km", fill=BM["green_text"],
                     anchor="e", font=("Consolas", 8, "bold"))
        c.create_text(cw - 10, 28, text=f"Az:{s['target_az']:.1f}  Spd:{s['target_speed']}", fill=BM["green_dim"],
                     anchor="e", font=("Consolas", 7))

        # Screen grid
        for i in range(8):
            y = cy + R + 20 + i * 20
            if y + 20 < ch:
                c.create_line(10, y, cw - 10, y, fill="#0A2A12", width=1)
                c.create_text(14, y + 9, text=f"SYS {i+1}", fill="#1A4A2A",
                             anchor="w", font=("Consolas", 7))
                c.create_text(cw - 14, y + 9, text="NORM", fill="#1A4A2A",
                             anchor="e", font=("Consolas", 7))

        # === SAG PANEL: Goşmaça dolandyryş ===
        r = self._right
        rw = r.winfo_width()
        rh = r.winfo_height()
        r.delete("all")
        if rw < 50 or rh < 50:
            return

        r.create_rectangle(0, 0, rw, rh, fill=BM["bg_panel"], outline="")

        # Sag panel indicator lamp
        r.create_rectangle(4, 6, rw - 4, 28, fill=BM["bg_button_green"], outline=BM["border"], width=2)
        r.create_text(rw // 2, 18, text="ISHE GOŞDURYLDY" if self.lang == "tm" else "ВКЛЮЧЕНО",
                     fill=BM["green_text"], font=("Segoe UI", 8, "bold"))

        # Knobs/controls
        y = 50
        r.create_text(rw // 2, y, text="DOLANDYRYS" if self.lang == "tm" else "УПРАВЛЕНИЕ",
                     fill=BM["green_dim"], font=("Segoe UI", 8, "bold"))
        y += 18
        r.create_line(14, y, rw - 14, y, fill=BM["border"], width=1)

        # Function buttons (military green style)
        buttons = [
            ("RLSN AÇ/ÝAP", s["rlsn"]),
            ("RLSO AÇ/ÝAP", s["rlso"]),
            ("SOWEŞ MODU", s["combat"]),
            ("RAKETA TAÝÝAR", s["missile_ready"]),
            ("OT ATYŞ", s["gun_ready"]),
            ("AWTO ZEŇZIRLE", True),
        ]

        y += 12
        for i, (name, active) in enumerate(buttons):
            by = y + i * 48
            bx = 14
            bw = rw - 28
            bh = 36

            # Button background
            btn_clr = BM["bg_button_green"] if active else BM["bg_dark"]
            r.create_rectangle(bx, by, bx + bw, by + bh, fill=btn_clr,
                             outline=BM["border"], width=2)

            # Active indicator line
            if active:
                r.create_rectangle(bx + 2, by + 2, bx + 6, by + bh - 2,
                                 fill=BM["green_glow"], outline="")

            # Icon and label
            icon_color = BM["green_glow"] if active else BM["red_indicator"]
            r.create_oval(bx + 14, by + 6, bx + 26, by + 18,
                         fill=icon_color, outline=BM["border"], width=1)
            r.create_text(bx + 36, by + bh // 2, text=name, fill=BM["white_cream"],
                         anchor="w", font=("Segoe UI", 7, "bold"))

            # Status text
            status_text = "AKTIW" if active else "PASSIW"
            status_color = BM["green_text"] if active else BM["text_dim"]
            r.create_text(bx + bw - 14, by + bh // 2, text=status_text, fill=status_color,
                         anchor="e", font=("Consolas", 7, "bold"))

        # Bottom: Sarf maglumatlary
        y_bottom = rh - 55
        r.create_line(14, y_bottom, rw - 14, y_bottom, fill=BM["border"], width=1)
        r.create_text(rw // 2, y_bottom + 14, text="SARF MAGLUMLARY" if self.lang == "tm" else "РАСХОД",
                     fill=BM["green_dim"], font=("Segoe UI", 8, "bold"))
        r.create_text(20, y_bottom + 30, text=f"Raketa:  {s['ammo_missile']}/12", fill=BM["text_light"],
                     anchor="w", font=("Consolas", 7))
        r.create_text(20, y_bottom + 42, text=f"30mm:    {s['ammo_gun']}/1400", fill=BM["text_light"],
                     anchor="w", font=("Consolas", 7))

    def destroy(self):
        self._running = False
        if self._anim_id:
            self.after_cancel(self._anim_id)
        super().destroy()
