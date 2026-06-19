"""
Dashboard — ÖŇ / SOŇ prototip (Tkinter)
=======================================
Bir penjirede çep = häzirki dizaýn, sag = premium dizaýn.
Işe goýbermek:  python scratch/dashboard_prototype.py

Görkezilýän 3 tehnika (sag tarapda):
  1. Tegelek burçly, "galdyrylan" (elevated) kartlar  — Canvas bilen
  2. Köşeşdirilen palitra + güýçli tipografiýa iýerarhiýasy + accent çäklendirme
  3. 8pt grid boşluk + sözbaşy accent çyzygy + wizual element (progress ring)
"""
import os
import sys
import tkinter as tk

# Repo kökündäki app.theme-den hakyky reňk/font (ÖŇ tarapyny dogry görkezmek üçin)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from app.theme import load_fonts, COLORS as OLD, FONTS as OLD_FONTS
    load_fonts()
except Exception:
    OLD = {
        "bg_primary": "#101113", "bg_card": "#1A1C1F", "border": "#21262d",
        "accent": "#5E7C3A", "accent_dim": "#4E6630", "text_primary": "#E2E4E9",
        "text_secondary": "#9BA1A6", "text_muted": "#5F6368",
        "success": "#00ff41", "warning": "#f0ad4e", "danger": "#ff4757", "info": "#17a2b8",
    }
    OLD_FONTS = {"h1": ("Roboto", 22, "bold"), "h3": ("Roboto", 15, "bold"),
                 "body": ("Roboto", 13), "small": ("Roboto", 11), "score": ("Sparon Demo", 36)}

# ── SOŇ — köşeşdirilen premium palitra ─────────────────────────────
NEW = {
    "bg":          "#0E0F11",   # esasy fon (biraz has çuň)
    "surface":     "#16181B",   # kart üsti (fondan ýagty = galdyrylan duýgy)
    "surface_2":   "#1C1F23",   # ýokary gatlak
    "border":      "#24272C",   # ýumşak serhet
    "border_soft": "#1E2125",   # has ýumşak
    "accent":      "#7AA64B",   # köşeşdirilen ýaşyl (neon däl)
    "accent_soft": "#3FB95022",
    "text":        "#EDEFF2",   # esasy tekst — ýagty, aýdyň
    "text_2":      "#A6ADB5",   # ikinji
    "text_3":      "#6B7178",   # öçügsi / caption
    "ok":          "#3FB950",   # köşeşen ýaşyl (neon #00ff41 däl)
    "warn":        "#D9A441",
    "bad":         "#E5534B",
    "info":        "#4B93C9",
}

F = "Roboto"          # custom font (theme.load_fonts ýükleýär)
F_DISPLAY = "Sparon Demo"


# ── Canvas kömekçileri ─────────────────────────────────────────────
def round_rect(cv, x1, y1, x2, y2, r, **kw):
    """Tegelek burçly dörtburçluk (smooth polygon)."""
    pts = [x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2,
           x2-r, y2, x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1]
    return cv.create_polygon(pts, smooth=True, **kw)


def ring(cv, cx, cy, rad, pct, color, track):
    """Progress ring (göterim)."""
    w = 9
    cv.create_oval(cx-rad, cy-rad, cx+rad, cy+rad, outline=track, width=w)
    if pct > 0:
        cv.create_arc(cx-rad, cy-rad, cx+rad, cy+rad, start=90,
                      extent=-3.6*pct, style="arc", outline=color, width=w)


# ── Mok maglumat ───────────────────────────────────────────────────
STATS = {
    "total_tests": 12, "avg_score": 74, "best_score": 92,
    "recent": [
        {"date": "2026-06-18", "section": "Top ulgamy",  "total": 10, "correct": 9, "score": 90, "t": 184},
        {"date": "2026-06-17", "section": "Radar (РЛСН)", "total": 10, "correct": 7, "score": 70, "t": 240},
        {"date": "2026-06-15", "section": "Raketa",        "total": 10, "correct": 5, "score": 50, "t": 301},
        {"date": "2026-06-14", "section": "Söweş maşyny",  "total": 10, "correct": 9, "score": 92, "t": 156},
    ],
}


# ════════════════════════════════════════════════════════════════════
#  ÖŇ  — häzirki dizaýnyň takyk göçürmesi
# ════════════════════════════════════════════════════════════════════
def build_before(parent):
    c = tk.Frame(parent, bg=OLD["bg_primary"])
    container = tk.Frame(c, bg=OLD["bg_primary"])
    container.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)

    tk.Label(container, text="📊  Netijeler", font=OLD_FONTS["h1"],
             fg=OLD["accent"], bg=OLD["bg_primary"], anchor="w").pack(fill=tk.X, pady=(0, 20))

    cards = tk.Frame(container, bg=OLD["bg_primary"])
    cards.pack(fill=tk.X, pady=(0, 24))
    data = [("Jemi synag", "12", OLD["info"]),
            ("Ortaça bal", "74%", OLD["warning"]),
            ("Iň ýokary", "92%", OLD["success"])]
    for i, (label, value, color) in enumerate(data):
        card = tk.Frame(cards, bg=OLD["bg_card"], highlightbackground=OLD["border"],
                        highlightthickness=1)
        card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0 if i == 0 else 8, 0))
        tk.Label(card, text=value, font=OLD_FONTS["score"], fg=color,
                 bg=OLD["bg_card"]).pack(pady=(20, 4))
        tk.Label(card, text=label, font=OLD_FONTS["body"], fg=OLD["text_secondary"],
                 bg=OLD["bg_card"]).pack(pady=(0, 16))

    tk.Label(container, text="Soňky netijeler", font=OLD_FONTS["h3"],
             fg=OLD["accent_dim"], bg=OLD["bg_primary"], anchor="w").pack(fill=tk.X, pady=(0, 12))

    head = tk.Frame(container, bg=OLD["bg_card"])
    head.pack(fill=tk.X)
    for h in ["Sene", "Bölüm", "Sorag", "Dogry", "Bal", "Wagt"]:
        tk.Label(head, text=h, font=("Segoe UI Semibold", 11), fg=OLD["accent"],
                 bg=OLD["bg_card"], width=12, anchor="center").pack(side=tk.LEFT, padx=1, ipady=6)
    for idx, r in enumerate(STATS["recent"]):
        bg = OLD["bg_card"] if idx % 2 == 0 else OLD["bg_primary"]
        row = tk.Frame(container, bg=bg)
        row.pack(fill=tk.X)
        sc = OLD["success"] if r["score"] >= 80 else OLD["warning"] if r["score"] >= 50 else OLD["danger"]
        vals = [r["date"], r["section"], str(r["total"]), str(r["correct"]),
                f"{r['score']}%", f"{r['t']//60}:{r['t']%60:02d}"]
        clrs = [OLD["text_secondary"], OLD["text_primary"], OLD["text_primary"],
                OLD["text_primary"], sc, OLD["text_muted"]]
        for v, cl in zip(vals, clrs):
            tk.Label(row, text=v, font=OLD_FONTS["small"], fg=cl, bg=bg, width=12,
                     anchor="center").pack(side=tk.LEFT, padx=1, ipady=4)
    return c


# ════════════════════════════════════════════════════════════════════
#  SOŇ  — premium dizaýn (3 tehnika)
# ════════════════════════════════════════════════════════════════════
def stat_card(parent, w, h, label, value, accent, pct=None):
    """Tehnika 1+2+3: tegelek burç, elevation, ring, tipografiýa."""
    cv = tk.Canvas(parent, width=w, height=h, bg=NEW["bg"], highlightthickness=0)
    # elevation: fondan ýagty üst + ýumşak serhet (garaňky UI-de "galdyrylan" = ýagtyrak)
    round_rect(cv, 1, 1, w-1, h-1, 16, fill=NEW["surface"], outline=NEW["border"])
    # ýokarky inçe highlight (bevel)
    cv.create_line(18, 2, w-18, 2, fill=NEW["surface_2"])

    if pct is not None:
        # Tehnika 3: wizual element — progress ring
        ring(cv, w-46, h//2, 26, pct, accent, NEW["border"])
        cv.create_text(w-46, h//2, text=f"{value}", font=(F, 15, "bold"), fill=NEW["text"])
        cv.create_text(24, 30, text=label.upper(), font=(F, 10, "bold"),
                       fill=NEW["text_3"], anchor="w")
        cv.create_text(24, 58, text="netije", font=(F, 12), fill=NEW["text_2"], anchor="w")
    else:
        # Tehnika 2: uly san + accent astyçyzyk + uppercase muted label
        cv.create_text(24, 26, text=label.upper(), font=(F, 10, "bold"),
                       fill=NEW["text_3"], anchor="w")
        cv.create_text(24, 64, text=str(value), font=(F, 34, "bold"),
                       fill=NEW["text"], anchor="w")
        cv.create_line(26, h-22, 26+44, h-22, fill=accent, width=3)
    return cv


def build_after(parent):
    c = tk.Frame(parent, bg=NEW["bg"])
    container = tk.Frame(c, bg=NEW["bg"])
    # Tehnika 3: has giň, dem alýan boşluk (8pt grid)
    container.pack(fill=tk.BOTH, expand=True, padx=28, pady=32)

    # Sözbaşy — accent çep çyzyk + öçügsi subtitle (iýerarhiýa)
    head = tk.Frame(container, bg=NEW["bg"])
    head.pack(fill=tk.X, pady=(0, 32))
    tk.Frame(head, bg=NEW["accent"], width=4, height=44).pack(side=tk.LEFT, padx=(0, 16))
    box = tk.Frame(head, bg=NEW["bg"])
    box.pack(side=tk.LEFT, anchor="w")
    tk.Label(box, text="Netijeler", font=(F, 24, "bold"), fg=NEW["text"],
             bg=NEW["bg"], anchor="w").pack(anchor="w")
    tk.Label(box, text="Synag statistikasy we taryhy", font=(F, 12),
             fg=NEW["text_3"], bg=NEW["bg"], anchor="w").pack(anchor="w")

    # Kartlar — tegelek burç + elevation + ring
    cards = tk.Frame(container, bg=NEW["bg"])
    cards.pack(fill=tk.X, pady=(0, 36))
    cw, ch, gap = 176, 120, 14
    stat_card(cards, cw, ch, "Jemi synag", "12", NEW["info"]).pack(side=tk.LEFT, padx=(0, gap))
    stat_card(cards, cw, ch, "Ortaça bal", "74", NEW["warn"], pct=74).pack(side=tk.LEFT, padx=(0, gap))
    stat_card(cards, cw, ch, "Iň ýokary", "92", NEW["ok"], pct=92).pack(side=tk.LEFT)

    # Bölüm sözbaşy — accent çyzykjyk
    sh = tk.Frame(container, bg=NEW["bg"])
    sh.pack(fill=tk.X, pady=(0, 14))
    tk.Frame(sh, bg=NEW["accent"], width=3, height=16).pack(side=tk.LEFT, padx=(0, 10))
    tk.Label(sh, text="Soňky netijeler", font=(F, 14, "bold"), fg=NEW["text"],
             bg=NEW["bg"]).pack(side=tk.LEFT)

    # Tablisa — tegelek burçly konteyner, çyzyksyz, ýumşak setir aýralygy
    tw = cw*3 + gap*2
    rows = STATS["recent"]
    th = 44 + len(rows)*40 + 12
    cv = tk.Canvas(container, width=tw, height=th, bg=NEW["bg"], highlightthickness=0)
    cv.pack(anchor="w")
    round_rect(cv, 1, 1, tw-1, th-1, 14, fill=NEW["surface"], outline=NEW["border"])

    cols = [("Sene", 96), ("Bölüm", 138), ("Sorag", 62), ("Dogry", 62), ("Bal", 80), ("Wagt", 60)]
    xs, x = [], 24
    for _, wd in cols:
        xs.append(x)
        x += wd
    # başlyk
    for (name, _), xx in zip(cols, xs):
        cv.create_text(xx, 26, text=name.upper(), font=(F, 9, "bold"),
                       fill=NEW["text_3"], anchor="w")
    cv.create_line(20, 44, tw-20, 44, fill=NEW["border_soft"])
    # setirler — zebra ýok, diňe ýumşak aýyryjy; bal reňkli "pill"
    y = 64
    for r in rows:
        sc = NEW["ok"] if r["score"] >= 80 else NEW["warn"] if r["score"] >= 50 else NEW["bad"]
        vals = [r["date"], r["section"], str(r["total"]), str(r["correct"])]
        for v, xx in zip(vals, xs[:4]):
            col = NEW["text_3"] if xx == xs[0] else NEW["text_2"] if xx != xs[1] else NEW["text"]
            cv.create_text(xx, y, text=v, font=(F, 11), fill=col, anchor="w")
        # Bal — reňkli pill (badge)
        bx = xs[4]
        round_rect(cv, bx, y-11, bx+52, y+11, 11, fill="", outline=sc)
        cv.create_text(bx+26, y, text=f"{r['score']}%", font=(F, 10, "bold"), fill=sc)
        # Wagt
        cv.create_text(xs[5], y, text=f"{r['t']//60}:{r['t']%60:02d}",
                       font=(F, 11), fill=NEW["text_3"], anchor="w")
        if r is not rows[-1]:
            cv.create_line(20, y+20, tw-20, y+20, fill=NEW["border_soft"])
        y += 40
    return c


# ════════════════════════════════════════════════════════════════════
def main():
    root = tk.Tk()
    root.title("Dashboard — ÖŇ / SOŇ  (FK-2000)")
    root.geometry("1340x760")
    root.configure(bg="#000000")

    # Başlyk zolagy
    top = tk.Frame(root, bg="#000000")
    top.pack(fill=tk.X, pady=(10, 0))
    tk.Label(top, text="ÖŇ — häzirki", font=(F, 13, "bold"), fg="#888",
             bg="#000000").pack(side=tk.LEFT, expand=True)
    tk.Label(top, text="SOŇ — premium", font=(F, 13, "bold"), fg=NEW["accent"],
             bg="#000000").pack(side=tk.LEFT, expand=True)

    body = tk.Frame(root, bg="#000000")
    body.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    left = build_before(body)
    left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    tk.Frame(body, bg="#2A2D32", width=2).pack(side=tk.LEFT, fill=tk.Y)
    right = build_after(body)
    right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    root.mainloop()


if __name__ == "__main__":
    main()
