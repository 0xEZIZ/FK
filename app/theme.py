"""
FK-2000 Bilim Merkezi — Military Dark Theme
============================================
Harby / kiber howpsuzlyk stilinde garaňky tema.
"""

# ── Reňk palitasy ──────────────────────────────────────────────
COLORS = {
    # Esasy fon reňkleri (logo fon reňki #101113 we töwerekleri)
    "bg_primary":      "#101113",   # Iň gara fon
    "bg_secondary":    "#161719",   # Gapdal panel fon
    "bg_card":         "#1A1C1F",   # Kart / blok fony
    "bg_input":        "#0C0D0F",   # Input meýdany
    "bg_hover":        "#1F2124",   # Hover effekti
    "bg_selected":     "#2D3B1C",   # Saýlanan element (harby ýaşyl öwüşgin)

    # Aksent reňkleri (logo aksent reňki #4E6630 töwerekleri)
    "accent":          "#5E7C3A",   # Esasy ýaşyl
    "accent_dim":      "#4E6630",   # Ýumşak ýaşyl (logodaky original)
    "accent_dark":     "#2A381A",   # Garaňky ýaşyl (fon)
    "accent_glow":     "#5E7C3A20", # Ýagtylyk effekti

    # Tekst reňkleri
    "text_primary":    "#E2E4E9",   # Esasy tekst
    "text_secondary":  "#9BA1A6",   # Goşmaça tekst
    "text_heading":    "#5E7C3A",   # Sözbaşy (logo ýaşyly)
    "text_muted":      "#5F6368",   # Öçügsi tekst

    # Çyzyk / serhet
    "border":          "#21262d",   # Adaty çyzyk
    "border_active":   "#00ff41",   # Aktiw çyzyk

    # Status reňkleri
    "success":         "#00ff41",
    "warning":         "#f0ad4e",
    "danger":          "#ff4757",
    "info":            "#17a2b8",

    # Ýörite
    "gold":            "#ffd700",
    "radar_green":     "#39ff14",
    "terminal_amber":  "#ffbf00",
}

import ctypes
import os
import sys

def load_fonts():
    """Custom fontlary (Roboto we Quantum) Windows-da ulanmaga taýýarlaýar."""
    try:
        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
        roboto_path = os.path.join(base_path, "Roboto-Medium.ttf")
        sparon_path = os.path.join(base_path, "Sparon-Demo.otf")
        
        # Load fonts via ctypes (GDI32 AddFontResourceExW)
        FR_PRIVATE = 0x10
        if os.path.exists(roboto_path):
            ctypes.windll.gdi32.AddFontResourceExW(roboto_path, FR_PRIVATE, 0)
        if os.path.exists(sparon_path):
            ctypes.windll.gdi32.AddFontResourceExW(sparon_path, FR_PRIVATE, 0)
    except Exception as e:
        print(f"Font loading error: {e}")

# ── Şrift ulgamy ───────────────────────────────────────────────
FONTS = {
    "h1":         ("Roboto", 22, "bold"),
    "h2":         ("Roboto", 18, "bold"),
    "h3":         ("Roboto", 15, "bold"),
    "body":       ("Roboto", 13),
    "body_large": ("Roboto", 14),
    "mono":       ("Roboto", 12),
    "small":      ("Roboto", 11),
    "button":     ("Roboto", 12, "bold"),
    "nav":        ("Roboto", 12),
    "nav_active": ("Roboto", 12, "bold"),
    "badge":      ("Roboto", 10, "bold"),
    "title_bar":  ("Roboto", 14, "bold"),
    "quiz_q":     ("Roboto", 16),
    "quiz_opt":   ("Roboto", 14),
    "score":      ("Sparon Demo", 36),
    "about_name": ("Roboto", 18, "bold"),
    "about_role": ("Roboto", 13),
    "sparon":     ("Sparon Demo", 20),
}

# ── Aralyk / ölçeg ────────────────────────────────────────────
SIZES = {
    "sidebar_width":    280,
    "padding":          16,
    "padding_small":    8,
    "padding_large":    24,
    "border_radius":    8,
    "icon_size":        20,
    "nav_item_height":  40,
    "header_height":    56,
    "scrollbar_width":  8,
}

# ── Navigasiýa bölümleri ──────────────────────────────────────
NAV_SECTIONS = [
    {"id": "home",       "icon": "🏠", "label_tm": "Baş sahypa",          "label_ru": "Главная"},
    {"id": "divider1",   "type": "divider"},
    {"id": "umumy",      "icon": "📋", "label_tm": "Umumy maglumat",      "label_ru": "Общие сведения"},
    {"id": "zrk_prez",   "icon": "🖼️", "label_tm": "FK-2000 tanyşdyryş",  "label_ru": "Презентация FK-2000"},
    {"id": "tech_prop",  "icon": "📜", "label_tm": "Tehniki teklip",      "label_ru": "Техническое предложение"},
    {"id": "sowes",      "icon": "🛡️", "label_tm": "Söweş maşyny",        "label_ru": "Боевая машина"},
    {"id": "zrpk",       "icon": "🎯", "label_tm": "ZRPK ulgamy",         "label_ru": "ЗРПК"},
    {"id": "top",        "icon": "🔫", "label_tm": "Puşka ulgamy",        "label_ru": "Пушка"},
    {"id": "raketa",     "icon": "🚀", "label_tm": "Raketa ulgamy",       "label_ru": "Ракета в ТПК"},
    {"id": "rlsn",       "icon": "📡", "label_tm": "Nyşan beriji radar (РЛСН)", "label_ru": "РЛСН"},
    {"id": "rlso",       "icon": "📡", "label_tm": "Gözleg radary (РЛСО)",      "label_ru": "РЛСО"},
    {"id": "ld2",        "icon": "📡", "label_tm": "Nyşan görkeziji RLS (NGRLS)", "label_ru": "РЛС ЦУ"},
    {"id": "dolandyrys", "icon": "🎯", "label_tm": "Söweş dolandyryşy",  "label_ru": "Система боевого управления"},
    {"id": "aragatnasyk","icon": "📞", "label_tm": "Aragatnaşyk",         "label_ru": "Оборудование связи"},
    {"id": "elektrik",   "icon": "⚡", "label_tm": "Elektrik üpjünçiligi","label_ru": "Электропитание"},
    {"id": "oeo",        "icon": "🔭", "label_tm": "Optoelektron ulgamy", "label_ru": "Система ОЭО"},
    {"id": "mpr",        "icon": "🔧", "label_tm": "MPR we PA",           "label_ru": "МПР и ПА"},
    {"id": "zyp",        "icon": "🗃️", "label_tm": "Ýustirowka we Maçta maşyny", "label_ru": "Машина юстировки и ЗИП"},
    {"id": "tzm",        "icon": "🚛", "label_tm": "Ýükleýji maşyn",     "label_ru": "ТЗМ"},
    {"id": "ups",        "icon": "🔋", "label_tm": "UPS ulgamy",          "label_ru": "УПС"},
    {"id": "shassi",     "icon": "🚗", "label_tm": "Şassi",              "label_ru": "Шасси"},
    {"id": "divider2",   "type": "divider"},
    {"id": "radar_classify", "icon": "🎯", "label_tm": "Nyşan analizi",      "label_ru": "Анализ целей"},
    {"id": "radar_phased",   "icon": "📶", "label_tm": "FAR şöhlesi",        "label_ru": "Луч ФАР"},
    {"id": "fire_zone",      "icon": "🔥", "label_tm": "Ýok ediş zonasy",  "label_ru": "Зона поражения"},
    {"id": "divider3",   "type": "divider"},
    {"id": "boevoy",     "icon": "🛡️", "label_tm": "Söweş maşyny",          "label_ru": "Боевая машина"},
    {"id": "upravleniye","icon": "🎮", "label_tm": "Dolandyryş paneli",     "label_ru": "Панель управления"},
    {"id": "sim3d",      "icon": "🎮", "label_tm": "3D Simulýator",        "label_ru": "3D Симулятор"},
    {"id": "cabin_pano", "icon": "🏠", "label_tm": "Kabina panorama",      "label_ru": "Панорама кабины"},
    {"id": "electro",       "icon": "⚡",  "label_tm": "Elektrosnabženiýe",   "label_ru": "Электроснабжение"},
    {"id": "dolandyrysh_sim","icon": "🎛️", "label_tm": "Dolandyryş paneli (АРМ)","label_ru": "АРМ боевого управления"},
    {"id": "rlsn_display",  "icon": "📟", "label_tm": "RLSN displeýi",       "label_ru": "Дисплей РЛСН"},
    {"id": "oeo_display",   "icon": "🖥️", "label_tm": "OEO displeýi",        "label_ru": "Дисплей ОЭО"},
    {"id": "tumbler_upr",   "icon": "🎚️", "label_tm": "Tumblerler · Dolandyryş","label_ru": "Тумблеры · Управление"},
    {"id": "tumbler_rlsn",  "icon": "🎚️", "label_tm": "Tumblerler · RLSN",   "label_ru": "Тумблеры · РЛСН"},
    {"id": "tumbler_oeo",   "icon": "🎚️", "label_tm": "Tumblerler · OEO",    "label_ru": "Тумблеры · ОЭО"},
    {"id": "quiz",       "icon": "📝", "label_tm": "Synag / Test",        "label_ru": "Тест / Экзамен"},
    {"id": "dashboard",  "icon": "📊", "label_tm": "Netijeler",           "label_ru": "Результаты"},
    {"id": "about",      "icon": "ℹ️",  "label_tm": "Programma barada",   "label_ru": "О программе"},
]

# ── Faýl atlary (section_id → markdown faýl ady) ──────────────
DOC_FILES = {
    "umumy":       "01_umumy",
    "zrk_prez":    "01b_zrk_prezentasiya",
    "tech_prop":   "01c_tehniki_teklip",
    "sowes":       "02_sowes_mashyny",
    "zrpk":        "02b_zrpk",
    "top":         "03_top_ulgamy",
    "raketa":      "04_raketa",
    "rlsn":        "05_rlsn",
    "rlso":        "06_rlso",
    "ld2":         "07_ld2",
    "dolandyrys":  "08_dolandyrys",
    "aragatnasyk": "09_aragatnasyk",
    "elektrik":    "10_elektrik",
    "oeo":         "11_oeo",
    "mpr":         "12_mpr",
    "zyp":         "13_zyp",
    "tzm":         "14_tzm",
    "ups":         "15_ups",
    "shassi":      "16_shassi",
}

# ── Radar oýun faýllary (section_id → HTML faýl ady) ─────────
RADAR_FILES = {
    "radar_classify": "deepseek_html_20260416_1887fb_ru.html",
}

# ── Özbaşdak HTML programmalar (section_id → çeşme ýoly, base_dir-den) ──
# Internetsiz işleýän standalone HTML faýllar. Build edilende html_apps
# bukjasyna goýulýar (FK2000.spec datas), dev-de çeşme ýerinden açylýar.
HTML_APPS = {
    "fire_zone":       "fire_zone/radar_coverage_3d_ru.html",
    # Doly 3D söweş simulýatory (React/Three.js standalone build) — raketa–dron
    # tutluşygy + kabina + tumblerler + displeýler, hemmesi bir faýlda. Çeşme:
    # external/DroneMissileSim → `npm run build:standalone` → FK2000-OEO-offline.html.
    # oeo_display bilen şol bir faýl; sim3d fragmentsiz (doly sim), oeo #oeo-görnüşi.
    "sim3d":           "FK2000-OEO-offline.html",
    # Kabina modullary — hersi göni açylýan aýratyn kart (kabina hub-syz-da).
    "electro":         "dolandyrysh_simulator.html#electro",   # elektroснабжение (КДУ) ekrany
    "dolandyrysh_sim": "dolandyrysh_simulator.html#combat",    # göni söweş dolandyryş paneli (АРМ)
    "rlsn_display":    "rlsn_display.html",                    # RLSN nyşan beriji displeý
    "oeo_display":     "FK2000-OEO-offline.html#oeo",          # optiko-elektron displeý
    "tumbler_upr":     "tumbler/panel.html?src=dolandyrysh.html&t=upr",       # dolandyryş tumblerleri
    "tumbler_rlsn":    "tumbler/panel.html?src=rlsn%20tumbler.html&t=rlsn",    # RLSN tumblerleri
    "tumbler_oeo":     "tumbler/panel.html?src=oeo%20tumbler.html&t=oeo",      # OEO tumblerleri
    # Interaktiw kabina — hakyky surat (kabinaa/kabina.png) + mouse bilen
    # aýlanmak (parallaks) + displeýe basanda degişli modul açylýar.
    "cabin_pano":      "kabina.html",
    "radar_phased":    "FARR/data/FAR.html",
    # Öňki Tkinter panellary — indi HTML ekwiwalentlerine gönükdirilen
    # (klassik Tkinter interfeýs aýryldy). Menýuda galýar, webview-de açylýar.
    "upravleniye":     "dolandyrysh_simulator.html#combat",   # Dolandyryş АРМ (radar + nyşanlar)
    "boevoy":          "tumbler/panel.html?src=dolandyrysh.html&t=upr",  # Söweş maşyny dolandyryş paneli
}

# ── Daşarky Python programmalar (section_id → entry skript, base_dir-den) ──
# HTML däl-de aýratyn proses bolup açylýan desktop simulýatorlar.
PY_APPS = {}

def apply_window_theme(root):

    """Windows penjire sözbaşysyny garaňky tema laýyklaýar (Dark Mode)."""
    try:
        import ctypes
        
        # Penjire ID-sini al
        root.update()
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        if hwnd == 0: 
            hwnd = root.winfo_id()
            
        # DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        # Windows 10 (1809+) we Windows 11 üçin garaňky tema
        dark_mode = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 20, ctypes.byref(dark_mode), ctypes.sizeof(dark_mode)
        )
        
        # DWMWA_CAPTION_COLOR = 35 (Windows 11 üçin)
        # Gaty gara däl-de, harby garaňky ýaşyl (#2A381A) ulanalyň
        # BGR formatynda: 0x1A382A
        color = ctypes.c_int(0x1A382A)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 35, ctypes.byref(color), ctypes.sizeof(color)
        )
        
        # DWMWA_TEXT_COLOR = 36 (Windows 11 üçin)
        text_color = ctypes.c_int(0xE2E4E9) # text_primary reňki
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 36, ctypes.byref(text_color), ctypes.sizeof(text_color)
        )
    except Exception:
        # Windows bolmasa ýa-da error bolsa sessiz geç
        pass

    # ── ttk Scrollbar Garaňky Tema Sazlamalary ────────────────────────
    try:
        from tkinter import ttk
        style = ttk.Style(root)
        
        # 'clam' temany ulanmak scrollbar-lary reňklemäge rugsat berýär
        style.theme_use("clam")
        
        # 1. Esasy mazmun üçin scrollbar (fon: bg_primary)
        style.configure(
            "Vertical.TScrollbar",
            troughcolor=COLORS["bg_primary"],
            background=COLORS["bg_card"],
            bordercolor=COLORS["bg_primary"],
            arrowcolor=COLORS["accent"],
            lightcolor=COLORS["bg_primary"],
            darkcolor=COLORS["bg_primary"],
            gripcount=0,
            arrowsize=10
        )
        style.map(
            "Vertical.TScrollbar",
            background=[("active", COLORS["accent_dim"]), ("pressed", COLORS["accent"])],
            arrowcolor=[("active", COLORS["success"]), ("pressed", COLORS["success"])]
        )

        # 2. Gapdal menu (Sidebar) üçin scrollbar (fon: bg_secondary)
        style.configure(
            "Sidebar.Vertical.TScrollbar",
            troughcolor=COLORS["bg_secondary"],
            background=COLORS["bg_card"],
            bordercolor=COLORS["bg_secondary"],
            arrowcolor=COLORS["accent"],
            lightcolor=COLORS["bg_secondary"],
            darkcolor=COLORS["bg_secondary"],
            gripcount=0,
            arrowsize=10
        )
        style.map(
            "Sidebar.Vertical.TScrollbar",
            background=[("active", COLORS["accent_dim"]), ("pressed", COLORS["accent"])],
            arrowcolor=[("active", COLORS["success"]), ("pressed", COLORS["success"])]
        )
    except Exception as e:
        print(f"Scrollbar styling error: {e}")

