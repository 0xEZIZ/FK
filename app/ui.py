"""
FK-2000 Bilim Merkezi — Dashboard premium UI komponentleri
===========================================================
Diňe Netijeler (Dashboard) bölümi üçin özbaşdak premium widgetler.
Öz palitrasy bar — esasy temadan (theme.py) GARAŞSYZ, şonuň üçin
programmanyň galan bölegine täsir etmeýär.
"""
import tkinter as tk

# ── Özbaşdak premium palitra (diňe dashboard üçin) ─────────────────
C = {
    "bg":          "#0E0F11",   # esasy fon
    "card":        "#16181B",   # kart üsti (galdyrylan duýgy)
    "surface_2":   "#1C1F23",   # ýokarky bevel
    "border":      "#24272C",   # ýumşak serhet
    "border_soft": "#1E2125",   # has ýumşak aýyryjy
    "accent":      "#7AA64B",   # köşeşdirilen ýaşyl
    "text":        "#EDEFF2",   # esasy tekst
    "text_2":      "#A6ADB5",   # ikinji tekst
    "text_3":      "#6B7178",   # öçügsi / caption
    "ok":          "#3FB950",
    "warn":        "#D9A441",
    "bad":         "#E5534B",
    "info":        "#4B93C9",
    "gold":        "#E3B341",
}
FF = "Roboto"        # custom font (theme.load_fonts ýükleýär)
RADIUS = 14


# ── Canvas çyzuw kömekçileri ───────────────────────────────────────
def round_rect(cv, x1, y1, x2, y2, r, **kw):
    """Canvas-da tegelek burçly dörtburçluk (smooth polygon)."""
    pts = [x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2,
           x2-r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1]
    return cv.create_polygon(pts, smooth=True, **kw)


def progress_ring(cv, cx, cy, rad, pct, color, track=None, width=9):
    """Göterim halkasy (0–100)."""
    track = track or C["border"]
    cv.create_oval(cx-rad, cy-rad, cx+rad, cy+rad, outline=track, width=width)
    if pct > 0:
        cv.create_arc(cx-rad, cy-rad, cx+rad, cy+rad, start=90,
                      extent=-3.6*min(pct, 100), style="arc",
                      outline=color, width=width)


def draw_pill(cv, x, y, text, color):
    """Canvas-da reňkli pill (badge) — serhetli."""
    tid = cv.create_text(x+13, y, text=text, fill=color, font=(FF, 10, "bold"),
                         anchor="w")
    bb = cv.bbox(tid)
    round_rect(cv, bb[0]-13, y-11, bb[2]+13, y+11, 11, fill="", outline=color)
    cv.tag_raise(tid)
    return bb[2]+13


# ── Kart (flat surface — pack/grid bilen) ──────────────────────────
def card(parent, **kw):
    return tk.Frame(parent, bg=C["card"], highlightbackground=C["border"],
                    highlightthickness=1, **kw)


# ── Sözbaşy — accent çep çyzyk + (islege bagly) subtitle ───────────
def section_header(parent, title, subtitle=None, big=False):
    wrap = tk.Frame(parent, bg=parent["bg"])
    bar_h = 44 if big else 18
    tk.Frame(wrap, bg=C["accent"], width=4 if big else 3,
             height=bar_h).pack(side=tk.LEFT, padx=(0, 14 if big else 10))
    box = tk.Frame(wrap, bg=parent["bg"])
    box.pack(side=tk.LEFT, anchor="w")
    tk.Label(box, text=title, font=(FF, 24, "bold") if big else (FF, 15, "bold"),
             fg=C["text"], bg=parent["bg"], anchor="w").pack(anchor="w")
    if subtitle:
        tk.Label(box, text=subtitle, font=(FF, 13) if big else (FF, 11),
                 fg=C["text_3"], bg=parent["bg"], anchor="w").pack(anchor="w")
    return wrap


# ── Stat kart (tegelek burç + elevation + ring) ────────────────────
def stat_card(parent, w, h, label, value, accent, pct=None, suffix=""):
    cv = tk.Canvas(parent, width=w, height=h, bg=parent["bg"], highlightthickness=0)
    round_rect(cv, 1, 1, w-1, h-1, RADIUS, fill=C["card"], outline=C["border"])
    cv.create_line(18, 2, w-18, 2, fill=C["surface_2"])

    if pct is not None:
        progress_ring(cv, w-46, h//2, 26, pct, accent)
        cv.create_text(w-46, h//2, text=f"{value}", font=(FF, 14, "bold"), fill=C["text"])
        cv.create_text(24, 30, text=label.upper(), font=(FF, 10, "bold"),
                       fill=C["text_3"], anchor="w")
        if suffix:
            cv.create_text(24, 58, text=suffix, font=(FF, 12), fill=C["text_2"], anchor="w")
    else:
        cv.create_text(24, 26, text=label.upper(), font=(FF, 10, "bold"),
                       fill=C["text_3"], anchor="w")
        cv.create_text(24, 66, text=f"{value}", font=(FF, 38, "bold"),
                       fill=C["text"], anchor="w")
        cv.create_line(26, h-22, 26+44, h-22, fill=accent, width=3)
    return cv


def score_color(score):
    return C["ok"] if score >= 80 else C["warn"] if score >= 50 else C["bad"]
