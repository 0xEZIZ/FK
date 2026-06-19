"""
FK-2000 SKK (Söweş Dolandyryş Kompleksi) Interfeýsi
=====================================================
SKK.jpg esasynda 100% tkinter bilen gaýtadan döredilen.
Tk.Frame + Canvas bilen doly harby komanda-söweş dolandyryş paneli.
"""

import tkinter as tk
import math
import time
import random
from datetime import datetime

# ── SKK Reňk Palitrasy (edil SKK.jpg-daky ýaly) ──
SKK = {
    "bg": "#080C14", "bg_card": "#0A1018", "bg_panel": "#060A10",
    "bg_radar": "#000B14", "bg_header": "#0A1628",
    "border": "#0A3D5C", "border_glow": "#0A5C8C", "accent": "#00B4FF",
    "text_accent": "#4A90D9", "text_bright": "#E0E0E0", "text_dim": "#4A6A8A",
    "text_medium": "#90CAF9", "text_time": "#4FC3F7", "text_gold": "#FFD54F",
    "threat_crit": "#FF1744", "threat_high": "#FF9100",
    "threat_med": "#FFEA00", "threat_low": "#00E676",
    "tbl_hdr": "#0A2030", "tbl_even": "#080C14", "tbl_odd": "#0C1420",
    "tbl_sep": "#0A1A28",
}


class SKKPanel(tk.Frame):
    """FK-2000 SKK — Esasy dolandyryş paneli."""

    def __init__(self, parent, lang="tm", **kwargs):
        super().__init__(parent, bg=SKK["bg"], **kwargs)
        self.lang = lang
        self._targets = []
        self._sweep = 0.0
        self._running = True
        self._last_t = time.time()
        self._next_id = 1
        self._anim_id = None

        self._init_targets()
        self._build()
        self._tick()

    def _init_targets(self):
        for _ in range(10):
            az = random.uniform(0, 360)
            dist = random.uniform(4000, 40000)
            rad = math.radians(az)
            threats = ["critical", "high", "medium", "low"]
            types = ["Fighter", "Bomber", "CruiseMissile", "Drone", "Helicopter"]
            weights_threat = [0.05, 0.15, 0.3, 1.0]
            weights_type = [0.2, 0.15, 0.15, 0.3, 0.2]
            self._targets.append({
                "id": self._next_id,
                "type": random.choices(types, weights=weights_type)[0],
                "x": dist * math.sin(rad),
                "y": dist * math.cos(rad),
                "speed": random.uniform(80, 750),
                "altitude": random.uniform(300, 11000),
                "distance": dist,
                "azimuth": az,
                "heading": random.uniform(0, 360),
                "threat": random.choices(threats, weights=weights_threat)[0],
                "status": "idle",
            })
            self._next_id += 1

    def _tick(self):
        if not self._running:
            return
        now = time.time()
        dt = now - self._last_t
        self._last_t = now
        self._sweep = (self._sweep + (15 * 360 / 60) * dt) % 360

        for t in self._targets:
            if t["status"] == "destroyed":
                continue
            hrad = math.radians(t["heading"])
            t["x"] += t["speed"] * dt * math.sin(hrad)
            t["y"] += t["speed"] * dt * math.cos(hrad)
            t["distance"] = math.sqrt(t["x"]**2 + t["y"]**2)
            t["azimuth"] = math.degrees(math.atan2(t["x"], t["y"])) % 360
        self._targets = [t for t in self._targets
                         if t["distance"] < 60000 and t["status"] != "destroyed"]

        if len(self._targets) < 25 and random.random() < 0.03:
            self._init_targets()

        self._redraw()
        self._anim_id = self.after(50, self._tick)

    def _build(self):
        self.columnconfigure(0, weight=0)  # sol sidebar
        self.columnconfigure(1, weight=1)  # esasy
        self.columnconfigure(2, weight=0)  # sag panel
        self.rowconfigure(0, weight=0)     # top bar
        self.rowconfigure(1, weight=1)     # content
        self.rowconfigure(2, weight=0)     # tablisa

        # ── ÇEP SIDEBAR ──
        sidebar = tk.Frame(self, bg=SKK["bg_panel"], width=64)
        sidebar.grid(row=0, column=0, rowspan=3, sticky="ns")
        sidebar.grid_propagate(False)

        sep_r = tk.Frame(sidebar, bg=SKK["border"], width=1)
        sep_r.place(relx=1.0, rely=0, relheight=1, anchor="ne")

        nav_icons = ["◉", "🎯", "🗺", "⚔", "📡", "🔫", "📊", "⚙"]
        for i, ic in enumerate(nav_icons):
            f = tk.Frame(sidebar, bg=SKK["bg_panel"])
            f.pack(pady=1)
            active = i == 0
            clr = "#00D4FF" if active else "#4A6A8A"
            tk.Label(f, text=ic, fg=clr, bg=SKK["bg_panel"],
                     font=("Segoe UI", 14)).pack(pady=8)

        # Aşaky status
        tk.Label(sidebar, text="⏻", fg="#00E676", bg=SKK["bg_panel"],
                 font=("Segoe UI", 12)).pack(side=tk.BOTTOM, pady=8)

        # ── ÝOKARKY STATUS BAR ──
        self._top_bar = tk.Canvas(self, bg="#0A0E14", height=36, highlightthickness=0)
        self._top_bar.grid(row=0, column=1, columnspan=2, sticky="ew")

        # ── RADAR CANVAS ──
        self._radar = tk.Canvas(self, bg=SKK["bg_radar"], highlightthickness=0)
        self._radar.grid(row=1, column=1, sticky="nsew")

        # ── SAG PANEL ──
        right = tk.Frame(self, bg=SKK["bg"], width=220)
        right.grid(row=1, column=2, sticky="ns")
        right.grid_propagate(False)
        sep_l = tk.Frame(right, bg=SKK["border"], width=1)
        sep_l.place(x=0, rely=0, relheight=1, anchor="nw")

        tk.Frame(right, bg=SKK["bg_header"], height=28).pack(fill=tk.X)
        tk.Label(right, text="NYŞAN MAGLUMATLARY", fg=SKK["text_accent"],
                 bg=SKK["bg_header"], font=("Segoe UI", 9, "bold")).pack(pady=4)

        self._info = tk.Frame(right, bg=SKK["bg"])
        self._info.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)

        # Legend
        lf = tk.Frame(right, bg=SKK["bg"])
        lf.pack(fill=tk.X, padx=12, pady=(0, 8))
        tk.Label(lf, text="HOWP DEREJELERI", fg=SKK["text_accent"],
                 bg=SKK["bg"], font=("Segoe UI", 8, "bold")).pack(anchor="w")
        for lbl, clr in [("CRITICAL", SKK["threat_crit"]), ("HIGH", SKK["threat_high"]),
                          ("MEDIUM", SKK["threat_med"]), ("LOW", SKK["threat_low"]),
                          ("FRIENDLY", "#448AFF")]:
            r = tk.Frame(lf, bg=SKK["bg"])
            r.pack(fill=tk.X, pady=1)
            tk.Frame(r, bg=clr, width=8, height=8).pack(side=tk.LEFT, padx=(0, 6))
            tk.Label(r, text=lbl, fg="#B0B0B0", bg=SKK["bg"],
                     font=("Consolas", 8)).pack(side=tk.LEFT)

        # ── AŞAKY TABLISA ──
        self._table_frame = tk.Frame(self, bg=SKK["bg"], height=160)
        self._table_frame.grid(row=2, column=1, columnspan=2, sticky="ew")
        self._table_frame.grid_propagate(False)
        tk.Frame(self._table_frame, bg=SKK["border"], height=1).pack(fill=tk.X, side=tk.TOP)

        hv = tk.Frame(self._table_frame, bg=SKK["bg_header"], height=24)
        hv.pack(fill=tk.X)
        headers = [("ID", 5), ("Type", 13), ("Speed", 7), ("Alt", 7),
                   ("Azim", 7), ("Dist", 7), ("Threat", 7), ("Status", 8)]
        for h, w in headers:
            tk.Label(hv, text=h, fg=SKK["text_accent"], bg=SKK["bg_header"],
                     font=("Consolas", 8, "bold"), width=w, anchor="w").pack(side=tk.LEFT, padx=1)

        self._table_content = tk.Frame(self._table_frame, bg=SKK["bg"])
        self._table_content.pack(fill=tk.BOTH, expand=True)

    def _redraw(self):
        # ── TOP BAR ──
        tb = self._top_bar
        w = tb.winfo_width()
        h = tb.winfo_height()
        tb.delete("all")
        if w < 20:
            return

        tb.create_text(14, h // 2, text="FK-2000 SKK", fill="#00D4FF",
                       anchor="w", font=("Segoe UI", 11, "bold"))
        tb.create_text(200, h // 2, text="SOWES DOLANDYRYS KOMPLEKSI",
                       fill=SKK["text_accent"], anchor="w", font=("Segoe UI", 7))

        now = datetime.now()
        tb.create_text(w - 16, h // 2, text=now.strftime("%Y-%m-%d  %H:%M:%S"),
                       fill=SKK["text_time"], anchor="e", font=("Consolas", 9))

        stx = w - 340
        tb.create_oval(stx - 10, h // 2 - 4, stx - 2, h // 2 + 4, fill="#00E676", outline="")
        tb.create_text(stx + 6, h // 2, text="STATUS: ONLINE",
                       fill=SKK["text_bright"], anchor="w", font=("Consolas", 9, "bold"))

        cnt = len([t for t in self._targets if t["status"] != "destroyed"])
        tb.create_text(stx + 140, h // 2, text=f"NY?ANLAR: {cnt}",
                       fill=SKK["text_gold"], anchor="w", font=("Consolas", 9, "bold"))
        tb.create_text(stx + 260, h // 2, text="SAZ",
                       fill="#00D4FF", anchor="w", font=("Segoe UI", 8, "bold"))
        tb.create_text(stx + 295, h // 2, text="PAUZA",
                       fill=SKK["text_gold"], anchor="w", font=("Segoe UI", 8, "bold"))

        # ── RADAR ──
        rd = self._radar
        rw = rd.winfo_width()
        rh = rd.winfo_height()
        rd.delete("all")
        if rw < 100 or rh < 100:
            return

        cx = rw // 2
        cy = rh // 2
        R = min(rw, rh) * 0.44

        # Rings
        ring_colors = ["#061E30", "#072438", "#082A40", "#083048", "#093650", "#0A3C58"]
        for i in range(6):
            r = R * (i + 1) / 6
            rd.create_oval(cx - r, cy - r, cx + r, cy + r,
                           outline=ring_colors[i], width=1)
            km = 45 * (i + 1) // 6
            rd.create_text(cx + r + 14, cy + 4, text=f"{km}km",
                           fill="#0A5C8C", anchor="w", font=("Consolas", 7))

        # Azimuths
        for deg in range(0, 360, 10):
            rad = math.radians(deg - 90)
            inner = R * 0.93 if deg % 30 == 0 else R * 0.96
            clr = "#0A3D5C" if deg % 30 == 0 else "#082138"
            lw = 1.5 if deg % 30 == 0 else 0.5
            rd.create_line(cx + math.cos(rad) * inner, cy + math.sin(rad) * inner,
                           cx + math.cos(rad) * R, cy + math.sin(rad) * R,
                           fill=clr, width=lw)

        for deg in [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330]:
            rad = math.radians(deg - 90)
            tx = cx + math.cos(rad) * (R + 14)
            ty = cy + math.sin(rad) * (R + 14)
            rd.create_text(tx, ty, text=f"{deg}°", fill="#0A5C8C",
                           font=("Consolas", 8))

        for lbl, deg in [("N", 0), ("NE", 45), ("E", 90), ("SE", 135),
                         ("S", 180), ("SW", 225), ("W", 270), ("NW", 315)]:
            rad = math.radians(deg - 90)
            tx = cx + math.cos(rad) * (R + 26)
            ty = cy + math.sin(rad) * (R + 26)
            rd.create_text(tx, ty, text=lbl, fill="#00B4FF",
                           font=("Segoe UI", 10, "bold"))

        # Crosshair
        rd.create_line(cx - R * 0.93, cy, cx + R * 0.93, cy,
                       fill="#0A3D5C", width=1)
        rd.create_line(cx, cy - R * 0.93, cx, cy + R * 0.93,
                       fill="#0A3D5C", width=1)
        rd.create_line(cx - 10, cy, cx - 3, cy, fill="#00D4FF", width=1.5)
        rd.create_line(cx + 3, cy, cx + 10, cy, fill="#00D4FF", width=1.5)
        rd.create_line(cx, cy - 10, cx, cy - 3, fill="#00D4FF", width=1.5)
        rd.create_line(cx, cy + 3, cx, cy + 10, fill="#00D4FF", width=1.5)
        rd.create_oval(cx - 2, cy - 2, cx + 2, cy + 2, fill="#00D4FF", outline="")
        rd.create_text(cx, cy + 18, text="FK-2000", fill="#00D4FF",
                       font=("Consolas", 7, "bold"))

        # Sweep
        srad = math.radians(self._sweep - 90)
        sx = cx + math.cos(srad) * R
        sy = cy + math.sin(srad) * R
        rd.create_line(cx, cy, sx, sy, fill="#00D4FF", width=1.5)

        # Targets
        scale = R / 45000.0
        tcolors = {"critical": "#FF1744", "high": "#FF9100",
                   "medium": "#FFEA00", "low": "#00E676"}
        for t in self._targets:
            tx = cx + t["x"] * scale
            ty = cy - t["y"] * scale
            if abs(tx - cx) > R or abs(ty - cy) > R:
                continue
            tc = tcolors.get(t["threat"], "#00E676")
            bsize = 4 + (2 if t["threat"] == "critical" else 0)
            rd.create_oval(tx - bsize * 2, ty - bsize * 2,
                           tx + bsize * 2, ty + bsize * 2,
                           outline=tc, width=1, dash=(1, 2))
            rd.create_oval(tx - bsize, ty - bsize, tx + bsize, ty + bsize,
                           fill=tc, outline="")
            rd.create_text(tx + bsize + 4, ty, text=f"T-{t['id']}",
                           fill="#E0E0E0", anchor="w", font=("Consolas", 7, "bold"))
            hrad = math.radians(t["heading"] - 90)
            rd.create_line(tx, ty, tx + math.cos(hrad) * 14,
                           ty + math.sin(hrad) * 14, fill=tc, width=1)

        # ── SAG MAGLUMAT ──
        for w in self._info.winfo_children():
            w.destroy()
        stats = [
            ("Umumy nyşan:", str(cnt), SKK["text_gold"]),
            ("Radar aralygy:", "45 km", SKK["text_medium"]),
            ("Sowus duzg.:", "AWTOMATIK", "#00E676"),
            ("Ulgam wagty:", now.strftime("%H:%M:%S"), SKK["text_time"]),
        ]
        for lbl, val, clr in stats:
            r = tk.Frame(self._info, bg=SKK["bg"])
            r.pack(fill=tk.X, pady=1)
            tk.Label(r, text=lbl, fg=SKK["text_dim"], bg=SKK["bg"],
                     font=("Segoe UI", 8)).pack(side=tk.LEFT)
            tk.Label(r, text=val, fg=clr, bg=SKK["bg"],
                     font=("Consolas", 8, "bold")).pack(side=tk.RIGHT)

        # Düwmeler
        btnf = tk.Frame(self._info, bg=SKK["bg"])
        btnf.pack(fill=tk.X, pady=(10, 0))
        for txt, clr in [("NYŞAN GOŞ", "#00D4FF"), ("HEMLA ÇAGYR", "#FF9100"),
                          ("AWTO GÖZLEG", "#00E676"), ("DURUZ", "#FF1744")]:
            b = tk.Label(btnf, text=txt, fg=clr, bg=SKK["bg_header"],
                         font=("Segoe UI", 7, "bold"), width=14, pady=3,
                         relief=tk.SOLID, borderwidth=1)
            b.pack(fill=tk.X, pady=2)
            try:
                b.bind("<Button-1>", self._make_btn_handler(txt))
            except Exception:
                pass

        # ── TABLISA ──
        for w in self._table_content.winfo_children():
            w.destroy()
        vis = sorted(self._targets, key=lambda t: t["distance"])[:6]
        tcolors = {"critical": "#FF1744", "high": "#FF9100",
                   "medium": "#FFEA00", "low": "#00E676"}
        tlbl = {"critical": "CRIT", "high": "HIGH", "medium": "MED", "low": "LOW"}

        for ri, t in enumerate(vis):
            bg = SKK["tbl_even"] if ri % 2 == 0 else SKK["tbl_odd"]
            row = tk.Frame(self._table_content, bg=bg, height=18)
            row.pack(fill=tk.X)
            row.pack_propagate(False)
            tc = tcolors.get(t["threat"], "#00E676")

            vals = [
                (f"  T-{t['id']:<4}", "#E0E0E0", 65),
                (f"{t['type'][:14]:<14}", "#B0B0B0", 110),
                (f"{t['speed']:6.0f}m/s", SKK["text_medium"], 60),
                (f"{t['altitude']:5.0f}m", SKK["text_medium"], 60),
                (f"{t['azimuth']:5.1f}°", SKK["text_medium"], 55),
                (f"{t['distance']/1000:4.1f}km", SKK["text_medium"], 55),
                (tlbl.get(t["threat"], "LOW"), tc, 55),
                ("○ IDLE", SKK["text_accent"], 60),
            ]
            for text, color, w in vals:
                tk.Label(row, text=text, fg=color, bg=bg,
                         font=("Consolas", 8, "bold"), width=8, anchor="w"
                         ).pack(side=tk.LEFT, padx=0)

    def _make_btn_handler(self, action):
        def handler(e):
            if action == "NYŞAN GOŞ":
                self._targets.append({
                    "id": self._next_id,
                    "type": random.choice(["Fighter", "Drone", "Helicopter"]),
                    "x": random.uniform(-20000, 20000),
                    "y": random.uniform(-20000, 20000),
                    "speed": random.uniform(100, 500),
                    "altitude": random.uniform(500, 8000),
                    "distance": math.sqrt(random.uniform(-20000, 20000)**2
                                         + random.uniform(-20000, 20000)**2),
                    "azimuth": 0,
                    "heading": random.uniform(0, 360),
                    "threat": "high",
                    "status": "idle",
                })
                self._next_id += 1
            elif action == "DURUZ":
                self._running = not self._running
                if self._running:
                    self._last_t = time.time()
                    self._tick()
        return handler

    def destroy(self):
        self._running = False
        if self._anim_id:
            self.after_cancel(self._anim_id)
        super().destroy()
