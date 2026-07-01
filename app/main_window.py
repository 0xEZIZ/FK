"""
FK-2000 Bilim Merkezi — Esasy penjiräniň kody
================================================
Ähli bölümleri birleşdirýän esasy penjire: navigasiýa,
dokument görüjisi, synag, gözleg, dashboard, about.
"""
import sys
import tkinter as tk
from tkinter import ttk
import time
import threading
from pathlib import Path
from PIL import Image, ImageTk
from app.theme import COLORS, FONTS, SIZES, NAV_SECTIONS, DOC_FILES, RADAR_FILES, HTML_APPS, load_fonts, apply_window_theme
from app.i18n import t
from app.sidebar import Sidebar
from app.doc_viewer import DocViewer
from app.quiz_engine import QuizEngine
from app.search_engine import SearchEngine
from app.dashboard import Dashboard
from app.about_dialog import AboutPanel
from app.simulator_v2 import FK2000SimulatorV2
from app.simulator_v3 import FK2000SimulatorV3
from app.skk_panel import SKKPanel
from app.boevoy_mashyn_panel import BoevoyMashynPanel
from app.cabin_panorama import CabinPanoramaViewer
from app.upravleniye_panel import UprPanel


class MainWindow:
    """FK-2000 Bilim Merkezi — esasy penjire."""

    def __init__(self, start_section=None):
        self._start_section = start_section
        load_fonts()
        self.root = tk.Tk()
        self.root.title("FK-2000 Bilim Merkezi")
        self.root.geometry("1280x800")
        self.root.minsize(1000, 600)
        self.root.configure(bg=COLORS["bg_primary"])
        apply_window_theme(self.root)
        try:
            self.root.state("zoomed")
        except Exception:
            pass

        # Esasy ýollary kesgitle
        self.lang = "tm"
        self.base_dir = Path(__file__).parent.parent
        self.docs_dir = self.base_dir / "docs" / self.lang
        self.docs_dir.mkdir(parents=True, exist_ok=True)
        self.quizzes_dir = self.base_dir / "quizzes"
        self.quizzes_dir.mkdir(parents=True, exist_ok=True)

        # Window Icon
        try:
            icon_path = self.base_dir / "app_icon.ico"
            if icon_path.exists():
                self.root.iconbitmap(str(icon_path))
        except Exception as e:
            print("Penjire nyşany ýüklenip bilinmedi:", e)

        # Motorlar
        self.quiz_engine = QuizEngine(str(self.quizzes_dir))
        self.search_engine = SearchEngine(str(self.docs_dir))
        self.quiz_engine.load_questions(self.lang)

        # Gözleg indeksini background thread-de gur
        self._build_search_index_async()

        # Quiz üçin ýagdaý
        self._quiz_questions = []
        self._quiz_answers = []
        self._quiz_current = 0
        self._quiz_start_time = 0

        # Surat keşi — logo diňe bir gezek ýüklenýär
        self._logo_cache = {}

        # ← Yza düwmesi: diňe gözleg → bölüm geçişinde işleýär
        self._search_return = None    # gözlege dolanmak üçin sorag (ýa None)

        self._build_ui()
        # Launcher-den belli bir bölüm bilen açylan bolsa, şoňa geç
        if self._start_section and self._start_section != "home":
            try:
                self.sidebar.set_active(self._start_section)
                self._render_section(self._start_section)
            except Exception:
                self._show_home()
        else:
            self._show_home()

    # ── Search index-i background-da gurmak ───────────────
    def _build_search_index_async(self):
        """Gözleg indeksini aýratyn thread-de gurýar (UI doňmaýar)."""
        def _build():
            self.search_engine.build_index()
        thread = threading.Thread(target=_build, daemon=True)
        thread.start()

    # ── Logo keşi ─────────────────────────────────────────
    def _get_logo(self, size):
        """Logo suratyny keşden alýar ýa-da ýükleýär."""
        if size in self._logo_cache:
            return self._logo_cache[size]
        try:
            # Ilki "main logo.png" gözle (esasy logo)
            logo_path = self.base_dir / "main logo.png"
            if not logo_path.exists():
                logo_path = self.base_dir / "taze main.png"
            if not logo_path.exists():
                logo_path = self.base_dir / "main.png"
            if not logo_path.exists():
                logo_path = self.base_dir / "logo main.png"
            if not logo_path.exists():
                logo_path = self.base_dir / "app" / "logo.png"

            if logo_path.exists():
                img = Image.open(logo_path)
                # Asyl aspekti saklap, berlen size içinde resize et
                img.thumbnail(size, Image.Resampling.LANCZOS)
                tk_img = ImageTk.PhotoImage(img)
                self._logo_cache[size] = tk_img
                return tk_img
        except Exception as e:
            print("Logo ýüklenip bilinmedi:", e)
        return None

    # ── UI gurluşy ────────────────────────────────────────
    def _build_ui(self):
        main = tk.Frame(self.root, bg=COLORS["bg_primary"])
        main.pack(fill=tk.BOTH, expand=True)

        self.sidebar = Sidebar(
            main, on_navigate=self._on_navigate,
            on_search=self._on_search, on_lang_toggle=self._on_lang_change)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)

        tk.Frame(main, bg=COLORS["border"], width=1).pack(side=tk.LEFT, fill=tk.Y)

        self.content_frame = tk.Frame(main, bg=COLORS["bg_primary"])
        self.content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.doc_viewer = DocViewer(self.content_frame, str(self.docs_dir))

        # ── ← Yza düwmesi (mazmunyň üstünde üzlüşip durýar, taryh bolanda) ──
        # main-iň çagasy — _clear_content ony ýok etmeýär.
        self.back_btn = tk.Label(
            main, text="← Yza", font=FONTS["button"],
            fg=COLORS["accent"], bg=COLORS["bg_card"],
            cursor="hand2", padx=14, pady=5,
        )
        self.back_btn.bind("<Button-1>", lambda e: self._go_back())
        self.back_btn.bind("<Enter>", lambda e: self.back_btn.config(
            bg=COLORS["bg_hover"], fg=COLORS["success"]))
        self.back_btn.bind("<Leave>", lambda e: self.back_btn.config(
            bg=COLORS["bg_card"], fg=COLORS["accent"]))

    # ── Mazmuny arassalamak ───────────────────────────────
    def _clear_content(self):
        """Mazmuny arassalaýar — widgetleri ýok edýär (memory leak öňüni alýar)."""
        for w in self.content_frame.winfo_children():
            if w is self.doc_viewer:
                w.pack_forget()
            else:
                w.destroy()

    # ── Navigasiýa ────────────────────────────────────────
    def _on_navigate(self, section_id):
        """Sidebar-dan navigasiýa — ← Yza düwmesini gizleýär."""
        self._search_return = None
        self._render_section(section_id)
        self._update_back_btn()

    # ── ← Yza: diňe gözleg → bölüm geçişinde işleýär ──────
    def _go_back(self):
        """Gözleg netijelerine dolanýar (gözlegden bölüme girilen bolsa)."""
        q = self._search_return
        if not q:
            return
        self._search_return = None
        self._clear_content()
        self._show_search_results(q)
        self._update_back_btn()

    def _update_back_btn(self):
        """← Yza düwmesini DIŇE gözlegden bölüme girilende görkezýär."""
        if not hasattr(self, "back_btn"):
            return
        if self._search_return:
            self.back_btn.config(text="← Yza" if self.lang == "tm" else "← Назад")
            self.back_btn.place(x=SIZES["sidebar_width"] + 14, y=10)
            self.back_btn.lift()
        else:
            self.back_btn.place_forget()

    def _render_section(self, section_id):
        # Navigasiýa bolanda highlight-y aýyr (gözlegden däl, menu-dan geçende)
        if hasattr(self, 'doc_viewer'):
            self.doc_viewer.clear_highlight()

        self._clear_content()

        if section_id == "home":
            self._show_home()
        elif section_id == "quiz":
            self._show_quiz_setup()
        elif section_id == "dashboard":
            self._show_dashboard()
        elif section_id == "about":
            self._show_about()
        elif section_id == "skk":
            self._show_skk()
        elif section_id == "boevoy":
            self._show_boevoy()
        elif section_id == "cabin_pano":
            self._show_cabin_pano()
        elif section_id == "simulator":
            self._show_simulator()
        elif section_id == "upravleniye":
            self._show_upravleniye()
        elif section_id in RADAR_FILES:
            self._show_radar_html(section_id)
        elif section_id in HTML_APPS:
            self._show_html_app(section_id)
        elif section_id in DOC_FILES:
            self._show_doc(section_id)

    def _on_lang_change(self, lang):
        self.lang = lang
        self.docs_dir = self.base_dir / "docs" / self.lang
        self.docs_dir.mkdir(parents=True, exist_ok=True)

        # Search engine ýolyny täzele we indeksi background-da täzeden gur
        self.search_engine.docs_dir = self.docs_dir
        self._build_search_index_async()

        self.quiz_engine.load_questions(lang)

        # DocViewer-iň docs_dir üýtgände file_cache awtomatik arassalanýar (property)
        self.doc_viewer.docs_dir = self.docs_dir

        # Dil çalşanda häzirki bölümi gaýtadan çyz, Yza düwmesini gizle
        self._search_return = None
        self._render_section(self.sidebar._current_id)
        self._update_back_btn()

    def _on_search(self, query):
        if not query or len(query) < 2:
            return
        try:
            print(f"[DEBUG] Gozleg: '{query}'")
            print(f"[DEBUG] Indeks ululygy: {self.search_engine.total_entries}")
        except:
            pass
        self._search_return = None   # gözleg sahypasynda Yza düwmesi bolmaly däl
        self._clear_content()
        self._show_search_results(query)
        self._update_back_btn()

    # ── Kömekçi: MouseWheel ähli child-lara ýaýradýar ────
    def _bind_mousewheel_recursive(self, widget, canvas):
        """MouseWheel wakasyny canvas-yň ähli children-laryna baglaýar."""
        widget.bind("<MouseWheel>",
                     lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))
        for child in widget.winfo_children():
            self._bind_mousewheel_recursive(child, canvas)

    def _create_scrollable_frame(self, parent):
        """Standart scrollable frame döredýär — canvas + scrollbar + inner."""
        canvas = tk.Canvas(parent, bg=COLORS["bg_primary"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=canvas.yview, style="Vertical.TScrollbar")
        inner = tk.Frame(canvas, bg=COLORS["bg_primary"])

        win_id = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>",
                    lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",
                     lambda e: canvas.itemconfig(win_id, width=e.width))
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # MouseWheel
        _mw = lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        canvas.bind("<MouseWheel>", _mw)
        inner.bind("<MouseWheel>", _mw)

        return canvas, inner

    # ══════════════════════════════════════════════════════
    #  HOME
    # ══════════════════════════════════════════════════════
    def _show_home(self):
        f = tk.Frame(self.content_frame, bg=COLORS["bg_primary"])
        f.pack(fill=tk.BOTH, expand=True)
        center = tk.Frame(f, bg=COLORS["bg_primary"])
        center.place(relx=0.5, rely=0.5, anchor="center")

        # Diňe logo - gaty uly, arassa
        logo_img = self._get_logo((800, 800))
        if logo_img:
            tk.Label(center, image=logo_img, bg=COLORS["bg_primary"]).pack()
        else:
            # Eger logo tapylmasa, uly nyşan
            tk.Label(center, text="⟐", font=("Consolas", 120),
                     fg=COLORS["accent"], bg=COLORS["bg_primary"]).pack()

    # ══════════════════════════════════════════════════════
    #  DOC VIEWER
    # ══════════════════════════════════════════════════════
    def _show_doc(self, section_id):
        filename = DOC_FILES.get(section_id, "")
        md_file = f"{filename}.md"
        # Krossdil gözleg-böküşden soň doc_viewer başga dilde galan bolup
        # biler — adaty nawigasiýada hemişe UI diline gaýtar.
        self.doc_viewer.docs_dir = self.docs_dir
        filepath = self.docs_dir / md_file
        if filepath.exists():
            self.doc_viewer.pack(fill=tk.BOTH, expand=True)
            self.doc_viewer.load_file(md_file)
        else:
            self.doc_viewer.pack(fill=tk.BOTH, expand=True)
            self.doc_viewer.load_text(f"# {section_id}\n\n{t('no_content', self.lang)}")

    # ══════════════════════════════════════════════════════
    #  RADAR HTML OÝUNLAR
    # ══════════════════════════════════════════════════════
    def _show_radar_html(self, section_id):
        """Radar oýny aýratyn penjirede açýar (täze Toplevel)."""
        filename = RADAR_FILES.get(section_id, "")
        if not filename:
            return

        # PyInstaller build edilende we build edilmedik wagtynda dogry ýoly tap
        if getattr(sys, 'frozen', False):
            radar_dir = Path(sys._MEIPASS) / "radargame"
        else:
            radar_dir = self.base_dir / "radargame"
        filepath = radar_dir / filename

        if not filepath.exists():
            f = tk.Frame(self.content_frame, bg=COLORS["bg_primary"])
            f.pack(fill=tk.BOTH, expand=True)
            center = tk.Frame(f, bg=COLORS["bg_primary"])
            center.place(relx=0.5, rely=0.5, anchor="center")
            tk.Label(center, text="⚠ HTML faýl tapylmady", font=FONTS["h2"],
                     fg=COLORS["danger"], bg=COLORS["bg_primary"]).pack()
            return

        # Bölüm adyny al
        section_name = section_id
        for item in NAV_SECTIONS:
            if item.get("id") == section_id:
                label_key = f"label_{self.lang}"
                section_name = item.get(label_key, item.get("label_tm", section_id))
                break

        # Täze penjire döret
        win = tk.Toplevel(self.root)
        win.title(f"FK-2000 — {section_name}")
        win.geometry("1200x800")
        win.configure(bg=COLORS["bg_primary"])
        win.minsize(900, 600)

        # Garaňky tema penjire üçin
        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(win.winfo_id())
            if hwnd == 0:
                hwnd = win.winfo_id()
            dark_mode = ctypes.c_int(1)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 20, ctypes.byref(dark_mode), ctypes.sizeof(dark_mode))
            color = ctypes.c_int(0x1A382A)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 35, ctypes.byref(color), ctypes.sizeof(color))
        except Exception:
            pass

        # Ikonka
        try:
            icon_path = self.base_dir / "app_icon.ico"
            if icon_path.exists():
                win.iconbitmap(str(icon_path))
        except Exception:
            pass

        # Ýokarky panel
        header = tk.Frame(win, bg=COLORS["bg_card"],
                          highlightbackground=COLORS["border"], highlightthickness=1)
        header.pack(fill=tk.X)

        tk.Label(header, text=f"  📡  {section_name}", font=FONTS["h3"],
                 fg=COLORS["accent"], bg=COLORS["bg_card"], anchor="w").pack(
                 side=tk.LEFT, padx=16, pady=10)

        # Penjire ýapmak düwmesi
        close_btn = tk.Label(header, text="✕  Ýap" if self.lang == "tm" else "✕  Закрыть",
                             font=FONTS["button"], fg=COLORS["text_secondary"],
                             bg=COLORS["bg_card"], cursor="hand2", padx=16, pady=6)
        close_btn.pack(side=tk.RIGHT, padx=8, pady=6)
        close_btn.bind("<Button-1>", lambda e: win.destroy())
        close_btn.bind("<Enter>", lambda e: close_btn.config(fg=COLORS["accent"]))
        close_btn.bind("<Leave>", lambda e: close_btn.config(fg=COLORS["text_secondary"]))

        # HTML-i görkezmek üçin web görkeziji
        import webbrowser
        webbrowser.open(str(filepath))

        # Penjire içinde habar
        info_frame = tk.Frame(win, bg=COLORS["bg_primary"])
        info_frame.pack(fill=tk.BOTH, expand=True)

        center = tk.Frame(info_frame, bg=COLORS["bg_primary"])
        center.place(relx=0.5, rely=0.4, anchor="center")

        tk.Label(center, text="📡", font=("Segoe UI Emoji", 64),
                 bg=COLORS["bg_primary"]).pack(pady=(0, 16))
        tk.Label(center, text=section_name, font=FONTS["h1"],
                 fg=COLORS["accent"], bg=COLORS["bg_primary"]).pack(pady=(0, 8))
        tk.Label(center, text="Brauzerde açyldy" if self.lang == "tm" else "Открыто в браузере",
                 font=FONTS["body_large"], fg=COLORS["text_secondary"],
                 bg=COLORS["bg_primary"]).pack(pady=(0, 4))
        tk.Label(center, text=str(filepath.name), font=FONTS["small"],
                 fg=COLORS["text_muted"], bg=COLORS["bg_primary"]).pack()

        # Täzeden açmak düwmesi
        reopen_btn = tk.Label(center, text="🔄  Täzeden aç" if self.lang == "tm" else "🔄  Открыть снова",
                              font=FONTS["button"], fg=COLORS["bg_primary"],
                              bg=COLORS["accent"], cursor="hand2", padx=24, pady=8)
        reopen_btn.pack(pady=20)
        reopen_btn.bind("<Button-1>", lambda e: webbrowser.open(str(filepath)))
        reopen_btn.bind("<Enter>", lambda e: reopen_btn.config(bg=COLORS["accent_dim"]))
        reopen_btn.bind("<Leave>", lambda e: reopen_btn.config(bg=COLORS["accent"]))

    def _show_html_app(self, section_id):
        """Özbaşdak (internetsiz) HTML programmany brauzerde açýar — Poraženiýa
        zonasy (3D) we Dolandyryş simulýatory üçin."""
        rel = HTML_APPS.get(section_id, "")
        if not rel:
            return

        # Build edilende html_apps bukjasynda, dev-de çeşme ýerinde
        if getattr(sys, 'frozen', False):
            filepath = Path(sys._MEIPASS) / "html_apps" / Path(rel).name
        else:
            filepath = self.base_dir / rel

        # Bölüm ady we ikony NAV_SECTIONS-dan
        section_name = section_id
        icon = "🌐"
        for item in NAV_SECTIONS:
            if item.get("id") == section_id:
                label_key = f"label_{self.lang}"
                section_name = item.get(label_key, item.get("label_tm", section_id))
                icon = item.get("icon", icon)
                break

        # Maglumat paneli (mazmun çarçuwasynda)
        info_frame = tk.Frame(self.content_frame, bg=COLORS["bg_primary"])
        info_frame.pack(fill=tk.BOTH, expand=True)
        center = tk.Frame(info_frame, bg=COLORS["bg_primary"])
        center.place(relx=0.5, rely=0.42, anchor="center")

        if not filepath.exists():
            tk.Label(center, text="⚠", font=("Segoe UI Emoji", 64),
                     fg=COLORS["danger"], bg=COLORS["bg_primary"]).pack(pady=(0, 16))
            tk.Label(center, text="HTML faýl tapylmady" if self.lang == "tm" else "HTML файл не найден",
                     font=FONTS["h2"], fg=COLORS["danger"], bg=COLORS["bg_primary"]).pack()
            tk.Label(center, text=str(filepath), font=FONTS["small"],
                     fg=COLORS["text_muted"], bg=COLORS["bg_primary"]).pack(pady=(8, 0))
            return

        # Brauzerde aç (internetsiz, file:// arkaly)
        import webbrowser
        webbrowser.open(filepath.as_uri())

        tk.Label(center, text=icon, font=("Segoe UI Emoji", 64),
                 bg=COLORS["bg_primary"]).pack(pady=(0, 16))
        tk.Label(center, text=section_name, font=FONTS["h1"],
                 fg=COLORS["accent"], bg=COLORS["bg_primary"]).pack(pady=(0, 8))
        tk.Label(center, text="Brauzerde açyldy" if self.lang == "tm" else "Открыто в браузере",
                 font=FONTS["body_large"], fg=COLORS["text_secondary"],
                 bg=COLORS["bg_primary"]).pack(pady=(0, 4))
        tk.Label(center, text=filepath.name, font=FONTS["small"],
                 fg=COLORS["text_muted"], bg=COLORS["bg_primary"]).pack()

        reopen_btn = tk.Label(center, text="🔄  Täzeden aç" if self.lang == "tm" else "🔄  Открыть снова",
                              font=FONTS["button"], fg=COLORS["bg_primary"],
                              bg=COLORS["accent"], cursor="hand2", padx=24, pady=8)
        reopen_btn.pack(pady=20)
        reopen_btn.bind("<Button-1>", lambda e: webbrowser.open(filepath.as_uri()))
        reopen_btn.bind("<Enter>", lambda e: reopen_btn.config(bg=COLORS["accent_dim"]))
        reopen_btn.bind("<Leave>", lambda e: reopen_btn.config(bg=COLORS["accent"]))

    # ══════════════════════════════════════════════════════
    #  SEARCH
    # ══════════════════════════════════════════════════════
    def _show_search_results(self, query):

        # Sorag dilini anykla — kiril ýazsa rusça, latyn ýazsa türkmençe
        # jogap we netijeler (iki dil hem doly indekslenen).
        qlang = self.search_engine.detect_lang(query)
        is_tm = (qlang == "tm")
        results = self.search_engine.search(query, lang=qlang)
        try:
            print(f"[DEBUG] Gozleg dili: {qlang}, netijeler: {len(results)}")
        except:
            pass
        f = tk.Frame(self.content_frame, bg=COLORS["bg_primary"])
        f.pack(fill=tk.BOTH, expand=True, padx=32, pady=24)

        # Başlyk
        title = f'🔍  Gözleg: "{query}"' if is_tm else f'🔍  Поиск: "{query}"'
        tk.Label(f, text=title, font=FONTS["h2"], fg=COLORS["accent"],
                 bg=COLORS["bg_primary"], anchor="w").pack(fill=tk.X, pady=(0, 4))

        count_text = f"{len(results)} netije tapyldy" if is_tm else f"Найдено: {len(results)}"
        tk.Label(f, text=count_text, font=FONTS["small"],
                 fg=COLORS["text_muted"], bg=COLORS["bg_primary"],
                 anchor="w").pack(fill=tk.X, pady=(0, 16))

        canvas, inner = self._create_scrollable_frame(f)

        # Bölüm atlarynyň mapping-ini döret (sorag diline görä dostlukly atlar)
        section_labels = {}
        for item in NAV_SECTIONS:
            if "id" in item:
                label_key = f"label_{qlang}"
                section_labels[item["id"]] = item.get(label_key, item.get("label_tm", item["id"]))

        # ── ★ Serkerde AI karty (DOLY LOKAL — internetsiz, dokumentlerden) ──
        # AI bulut däl: gözleg motory iň gabat gelýän dokument böleklerini tapýar.
        hits = self.search_engine.local_answer(query, max_lines=3, lang=qlang)
        if hits:
            ans_card = tk.Frame(inner, bg=COLORS["bg_card"],
                                highlightbackground=COLORS["accent"], highlightthickness=2)
            ans_card.pack(fill=tk.X, pady=(0, 12))
            hdr = "★ Serkerde AI" if is_tm else "★ Командир AI"
            sub = "resminamalara esaslanýar" if is_tm else "на основе документов"
            tk.Label(ans_card, text=hdr, font=FONTS["h3"],
                     fg=COLORS["accent"], bg=COLORS["bg_card"],
                     anchor="w", padx=12).pack(fill=tk.X, pady=(8, 0))
            tk.Label(ans_card, text=sub, font=FONTS["small"],
                     fg=COLORS["text_muted"], bg=COLORS["bg_card"],
                     anchor="w", padx=12).pack(fill=tk.X, pady=(0, 6))
            for h in hits:
                # Her jogap bölegi — basylanda kitapdaky şol ýere bökýär (highlight bilen)
                hit = tk.Frame(ans_card, bg=COLORS["bg_card"], cursor="hand2")
                hit.pack(fill=tk.X, pady=(2, 8))
                friendly = section_labels.get(h.get("section_id", ""), h.get("heading", ""))
                if friendly:
                    tk.Label(hit, text=f"›  {friendly}", font=FONTS["small"],
                             fg="#9ACD32", bg=COLORS["bg_card"],
                             anchor="w", padx=12).pack(fill=tk.X, pady=(2, 0))
                tk.Label(hit, text=h["text"], font=FONTS["body"],
                         fg=COLORS["text_primary"], bg=COLORS["bg_card"],
                         anchor="w", padx=12, wraplength=720,
                         justify=tk.LEFT).pack(fill=tk.X, pady=(0, 2))
                hsec = h.get("section_id", "")
                hlang = h.get("lang", qlang)
                hhead = h.get("heading", "")
                jump = (lambda e, s=hsec, q=query, lg=hlang, hd=hhead:
                        self._jump_to_doc(s, q, lg, hd))
                for w in (hit, *hit.winfo_children()):
                    w.bind("<Button-1>", jump)

        for r in results:
            card = tk.Frame(inner, bg=COLORS["bg_card"], cursor="hand2",
                            highlightbackground="#9ACD32", highlightthickness=1)
            card.pack(fill=tk.X, pady=3)

            sid = r["section_id"]
            friendly_name = section_labels.get(sid, r["file"])

            tk.Label(card, text=f"📄 {friendly_name}  ›  {r['heading']}",
                     font=FONTS["small"], fg="#9ACD32",
                     bg=COLORS["bg_card"], anchor="w", padx=12).pack(fill=tk.X, pady=(8, 2))
            tk.Label(card, text=r["snippet"], font=FONTS["body"],
                     fg=COLORS["text_primary"], bg=COLORS["bg_card"],
                     anchor="w", padx=12, wraplength=700,
                     justify=tk.LEFT).pack(fill=tk.X, pady=(2, 8))

            # Event handler-lar — query we dili dogry geçirmek
            query_for_highlight = query
            result_lang = r.get("lang", qlang)

            result_heading = r.get("heading", "")

            def make_click_handler(section, q, lg, hd):
                """Closure — her kart üçin aýratyn handler döredýär."""
                return lambda e: self._jump_to_doc(section, q, lg, hd)

            click_handler = make_click_handler(sid, query_for_highlight, result_lang, result_heading)

            # Karta we onuň ähli child-laryna click handler goş
            card.bind("<Button-1>", click_handler)

            # Hover effekti - haki reňk bilen
            def make_hover_handlers(c):
                def on_enter(e):
                    c.config(highlightbackground="#B8E356", highlightthickness=2)
                def on_leave(e):
                    c.config(highlightbackground="#9ACD32", highlightthickness=1)
                return on_enter, on_leave

            enter_h, leave_h = make_hover_handlers(card)
            card.bind("<Enter>", enter_h)
            card.bind("<Leave>", leave_h)

            for child in card.winfo_children():
                child.bind("<Button-1>", click_handler)
                child.bind("<Enter>", enter_h)
                child.bind("<Leave>", leave_h)
                child.bind("<MouseWheel>",
                           lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

    def _jump_to_doc(self, section_id, query=None, lang=None, heading=None):
        """Gözleg netijesinden dokumente geçýär; ← Yza düwmesini açýar."""
        if query:
            self._search_return = query
        self._render_doc_jump(section_id, query, lang, heading)
        self._update_back_btn()

    def _render_doc_jump(self, section_id, query=None, lang=None, heading=None):
        """Dokumenti ýükläp, sorag sözlerini highlight edýär we şol ýere süýşýär.

        lang — netijäniň dili (sorag rusça bolsa 'ru'). UI dilinden tapawutly
        bolsa, dokument şol dilden ýüklenýär (krossdil böküş).
        heading — netijäniň başlygy (anchor) — şol bölüme süýşmek üçin.
        """
        # Gözleg meýdançasynyň focus-yny aýyr
        if hasattr(self, 'sidebar'):
            self.sidebar.focus_set()

        target_dir = (self.base_dir / "docs" / lang) if lang else self.docs_dir

        def load_in_lang(real_id):
            """Dokumenti dogry dilden ýükleýär we sözi highlight edýär."""
            filename = DOC_FILES.get(real_id, real_id)
            md_file = f"{filename}.md"
            self._clear_content()
            self.doc_viewer.docs_dir = target_dir
            self.doc_viewer.pack(fill=tk.BOTH, expand=True)
            if (target_dir / md_file).exists():
                self.doc_viewer.load_file(md_file)
            else:
                self.doc_viewer.load_text(f"# {real_id}\n\n{t('no_content', self.lang)}")
            if query:
                self.root.after(150, lambda: self.doc_viewer.find_and_highlight(query, heading))

        for item in NAV_SECTIONS:
            if item.get("id") == section_id or DOC_FILES.get(item.get("id")) == section_id:
                real_id = item.get("id", section_id)
                self.sidebar.set_active(real_id)
                load_in_lang(real_id)
                return
        # Eger NAV_SECTIONS-da tapylmasa, göni section_id bilen synanyş
        load_in_lang(section_id)

    # ══════════════════════════════════════════════════════
    #  QUIZ SETUP
    # ══════════════════════════════════════════════════════
    def _show_quiz_setup(self):
        f = tk.Frame(self.content_frame, bg=COLORS["bg_primary"])
        f.pack(fill=tk.BOTH, expand=True)
        center = tk.Frame(f, bg=COLORS["bg_primary"])
        center.place(relx=0.5, rely=0.4, anchor="center")

        tk.Label(center, text="📝", font=("Segoe UI", 48),
                 bg=COLORS["bg_primary"]).pack(pady=(0, 8))
        tk.Label(center, text=t("quiz", self.lang), font=FONTS["h1"],
                 fg=COLORS["accent"], bg=COLORS["bg_primary"]).pack(pady=(0, 8))
        tk.Label(center, text=t("quiz_instructions", self.lang),
                 font=FONTS["body"], fg=COLORS["text_secondary"],
                 bg=COLORS["bg_primary"], wraplength=500,
                 justify=tk.CENTER).pack(pady=(0, 24))

        total = self.quiz_engine.question_count
        avail = f"Bar bolan soraglar: {total}" if self.lang == "tm" else f"Доступно вопросов: {total}"
        tk.Label(center, text=avail, font=FONTS["small"],
                 fg=COLORS["text_muted"], bg=COLORS["bg_primary"]).pack(pady=(0, 16))

        opt_frame = tk.Frame(center, bg=COLORS["bg_card"],
                             highlightbackground=COLORS["border"], highlightthickness=1)
        opt_frame.pack(padx=40, pady=(0, 20))

        inner = tk.Frame(opt_frame, bg=COLORS["bg_card"])
        inner.pack(padx=24, pady=20)

        count_label = t("select_count", self.lang)
        tk.Label(inner, text=count_label, font=FONTS["body"],
                 fg=COLORS["text_primary"], bg=COLORS["bg_card"],
                 anchor="w").grid(row=0, column=0, sticky="w", pady=4, padx=(0, 16))
        self._quiz_count_var = tk.IntVar(value=10)
        counts_frame = tk.Frame(inner, bg=COLORS["bg_card"])
        counts_frame.grid(row=0, column=1, sticky="w")
        for c in [5, 10, 20, 30, 40, 50]:
            rb = tk.Radiobutton(counts_frame, text=str(c), variable=self._quiz_count_var,
                                value=c, bg=COLORS["bg_card"], fg=COLORS["text_primary"],
                                selectcolor=COLORS["bg_primary"], activebackground=COLORS["bg_card"],
                                activeforeground=COLORS["accent"], font=FONTS["body"])
            rb.pack(side=tk.LEFT, padx=6)

        start_btn = tk.Label(center, text=f"▶  {t('start_quiz', self.lang)}",
                             font=FONTS["button"], fg=COLORS["bg_primary"],
                             bg=COLORS["accent"], cursor="hand2",
                             padx=32, pady=10)
        start_btn.pack(pady=8)
        start_btn.bind("<Button-1>", lambda e: self._start_quiz())
        start_btn.bind("<Enter>", lambda e: start_btn.config(bg=COLORS["accent_dim"]))
        start_btn.bind("<Leave>", lambda e: start_btn.config(bg=COLORS["accent"]))

    def _start_quiz(self):
        count = self._quiz_count_var.get()
        self._quiz_questions = self.quiz_engine.generate_test(count)
        if not self._quiz_questions:
            return
        self._quiz_answers = [-1] * len(self._quiz_questions)
        self._quiz_current = 0
        self._quiz_start_time = time.time()
        self._clear_content()
        self._show_quiz_question()

    def _show_quiz_question(self):
        self._clear_content()
        idx = self._quiz_current
        q = self._quiz_questions[idx]
        total = len(self._quiz_questions)

        f = tk.Frame(self.content_frame, bg=COLORS["bg_primary"])
        f.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)

        # Progress bar
        prog_f = tk.Frame(f, bg=COLORS["bg_card"], height=6)
        prog_f.pack(fill=tk.X, pady=(0, 20))
        prog_f.pack_propagate(False)
        pct = (idx + 1) / total
        bar = tk.Frame(prog_f, bg=COLORS["accent"])
        bar.place(x=0, y=0, relheight=1, relwidth=pct)

        tk.Label(f, text=f"{t('questions', self.lang)} {idx+1} / {total}",
                 font=FONTS["small"], fg=COLORS["text_muted"],
                 bg=COLORS["bg_primary"], anchor="w").pack(fill=tk.X, pady=(0, 12))

        tk.Label(f, text=q.get("question", ""), font=FONTS["quiz_q"],
                 fg=COLORS["text_primary"], bg=COLORS["bg_primary"],
                 anchor="w", wraplength=700, justify=tk.LEFT).pack(fill=tk.X, pady=(0, 20))

        self._quiz_selected = tk.IntVar(value=self._quiz_answers[idx])
        options = q.get("_shuffled_options", q.get("options", []))
        letters = "ABCD"
        for i, opt in enumerate(options):
            opt_text = opt if not opt.startswith(("A)", "B)", "C)", "D)")) else opt[2:].strip()
            opt_frame = tk.Frame(f, bg=COLORS["bg_card"], cursor="hand2",
                                 highlightbackground=COLORS["border"], highlightthickness=1)
            opt_frame.pack(fill=tk.X, pady=3)
            rb = tk.Radiobutton(opt_frame, text=f"  {letters[i]})  {opt_text}",
                                variable=self._quiz_selected, value=i,
                                font=FONTS["quiz_opt"], fg=COLORS["text_primary"],
                                bg=COLORS["bg_card"], selectcolor=COLORS["accent_dark"],
                                activebackground=COLORS["bg_hover"],
                                activeforeground=COLORS["accent"],
                                anchor="w", padx=12, pady=8)
            rb.pack(fill=tk.X)

        btn_frame = tk.Frame(f, bg=COLORS["bg_primary"])
        btn_frame.pack(fill=tk.X, pady=24)

        # Duýduryş ýazgysy
        self._quiz_warning_label = tk.Label(btn_frame, text="",
                                             font=FONTS["small"],
                                             fg=COLORS["warning"],
                                             bg=COLORS["bg_primary"])
        self._quiz_warning_label.pack(side=tk.LEFT)

        is_last = idx == total - 1
        btn_text = t("finish_quiz", self.lang) if is_last else t("next_question", self.lang)
        btn_icon = "✓" if is_last else "→"

        next_btn = tk.Label(btn_frame, text=f"  {btn_icon}  {btn_text}  ",
                            font=FONTS["button"], fg=COLORS["bg_primary"],
                            bg=COLORS["accent"], cursor="hand2", pady=8)
        next_btn.pack(side=tk.RIGHT)
        next_btn.bind("<Button-1>", lambda e: self._next_quiz_question())
        next_btn.bind("<Enter>", lambda e: next_btn.config(bg=COLORS["accent_dim"]))
        next_btn.bind("<Leave>", lambda e: next_btn.config(bg=COLORS["accent"]))

    def _next_quiz_question(self):
        if self._quiz_selected.get() == -1:
            warn_text = ("⚠ Jogap saýlaň!" if self.lang == "tm"
                         else "⚠ Выберите ответ!")
            self._quiz_warning_label.config(text=warn_text)
            return

        self._quiz_warning_label.config(text="")
        self._quiz_answers[self._quiz_current] = self._quiz_selected.get()

        if self._quiz_current < len(self._quiz_questions) - 1:
            self._quiz_current += 1
            self._show_quiz_question()
        else:
            elapsed = time.time() - self._quiz_start_time
            result = self.quiz_engine.calculate_results(
                self._quiz_questions, self._quiz_answers, elapsed)
            self._show_quiz_results(result)

    def _show_quiz_results(self, result):
        self._clear_content()
        f = tk.Frame(self.content_frame, bg=COLORS["bg_primary"])
        f.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)

        tk.Label(f, text=t("quiz_result", self.lang), font=FONTS["h1"],
                 fg=COLORS["accent"], bg=COLORS["bg_primary"]).pack(pady=(0, 20))

        score_color = (COLORS["success"] if result["score"] >= 80
                       else COLORS["warning"] if result["score"] >= 50
                       else COLORS["danger"])

        score_f = tk.Frame(f, bg=COLORS["bg_card"],
                           highlightbackground=score_color, highlightthickness=2)
        score_f.pack(pady=(0, 20))
        tk.Label(score_f, text=f"{result['score']}%", font=FONTS["score"],
                 fg=score_color, bg=COLORS["bg_card"], padx=40, pady=16).pack()

        stats_f = tk.Frame(f, bg=COLORS["bg_primary"])
        stats_f.pack(pady=(0, 20))
        mins = int(result["time_seconds"]) // 60
        secs = int(result["time_seconds"]) % 60
        info_items = [
            (t("correct", self.lang), f"{result['correct']}/{result['total']}", COLORS["success"]),
            (t("incorrect", self.lang), f"{result['total']-result['correct']}", COLORS["danger"]),
            (t("time_spent", self.lang), f"{mins}:{secs:02d}", COLORS["info"]),
        ]
        for label, val, clr in info_items:
            item_f = tk.Frame(stats_f, bg=COLORS["bg_card"], padx=20, pady=10)
            item_f.pack(side=tk.LEFT, padx=6)
            tk.Label(item_f, text=val, font=FONTS["h2"], fg=clr,
                     bg=COLORS["bg_card"]).pack()
            tk.Label(item_f, text=label, font=FONTS["small"],
                     fg=COLORS["text_muted"], bg=COLORS["bg_card"]).pack()

        # ── Motivasion ýazgy we Maslahat ──
        score = result["score"]
        if score >= 80:
            motiv_key = "motiv_high"
            m_color = COLORS["success"]
        elif score >= 50:
            motiv_key = "motiv_mid"
            m_color = COLORS["warning"]
        else:
            motiv_key = "motiv_low"
            m_color = COLORS["danger"]

        motiv_f = tk.Frame(f, bg=COLORS["bg_primary"])
        motiv_f.pack(pady=(0, 20), fill=tk.X)
        tk.Label(motiv_f, text=t(motiv_key, self.lang), font=("Consolas", 14, "bold"),
                 fg=m_color, bg=COLORS["bg_primary"], justify=tk.CENTER).pack()

        # Gowşak bölümleri anyklamak we maslahat bermek
        weak_sections = set()
        for d in result.get("details", []):
            if not d["is_correct"] and "section" in d:
                weak_sections.add(d["section"])

        if weak_sections:
            advice_f = tk.Frame(f, bg=COLORS["bg_card"],
                                highlightbackground=COLORS["border"], highlightthickness=1)
            advice_f.pack(pady=(0, 20), fill=tk.X, padx=40)
            
            tk.Label(advice_f, text=f"💡 {t('study_advice', self.lang)}:", font=FONTS["h3"],
                     fg=COLORS["accent"], bg=COLORS["bg_card"], anchor="w").pack(fill=tk.X, padx=16, pady=(12, 4))
            tk.Label(advice_f, text=t("advice_intro", self.lang), font=FONTS["body"],
                     fg=COLORS["text_primary"], bg=COLORS["bg_card"], anchor="w").pack(fill=tk.X, padx=16, pady=(0, 8))
            
            for sec in weak_sections:
                sec_name = t(f"sec_{sec}", self.lang)
                tk.Label(advice_f, text=f"  ▸ {sec_name}", font=FONTS["body"],
                         fg=COLORS["danger"], bg=COLORS["bg_card"], anchor="w").pack(fill=tk.X, padx=24, pady=2)
            tk.Frame(advice_f, bg=COLORS["bg_card"], height=12).pack()

        # Detail scrollable
        canvas, inner = self._create_scrollable_frame(f)

        for i, d in enumerate(result.get("details", [])):
            bg = COLORS["accent_dark"] if d["is_correct"] else "#2d1515"
            border_c = COLORS["success"] if d["is_correct"] else COLORS["danger"]
            card = tk.Frame(inner, bg=bg, highlightbackground=border_c, highlightthickness=1)
            card.pack(fill=tk.X, pady=3, padx=4)
            icon = "✅" if d["is_correct"] else "❌"
            tk.Label(card, text=f"{icon}  {i+1}. {d['question']}", font=FONTS["body"],
                     fg=COLORS["text_primary"], bg=bg, anchor="w",
                     wraplength=650, justify=tk.LEFT, padx=12, pady=(8, 2)).pack(fill=tk.X)
            if d.get("explanation"):
                tk.Label(card, text=f"💡 {d['explanation']}", font=FONTS["small"],
                         fg=COLORS["text_secondary"], bg=bg, anchor="w",
                         wraplength=650, justify=tk.LEFT, padx=12, pady=(2, 8)).pack(fill=tk.X)
            # MouseWheel
            for child_w in card.winfo_children():
                child_w.bind("<MouseWheel>",
                             lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))
            card.bind("<MouseWheel>",
                      lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        btn_f = tk.Frame(f, bg=COLORS["bg_primary"])
        btn_f.pack(fill=tk.X, pady=12, side=tk.BOTTOM)
        retry = tk.Label(btn_f, text=f"🔄  {t('try_again', self.lang)}",
                         font=FONTS["button"], fg=COLORS["bg_primary"],
                         bg=COLORS["accent"], cursor="hand2", padx=20, pady=8)
        retry.pack(side=tk.RIGHT)
        retry.bind("<Button-1>", lambda e: (self._clear_content(), self._show_quiz_setup()))

    # ══════════════════════════════════════════════════════
    #  DASHBOARD
    # ══════════════════════════════════════════════════════
    def _show_dashboard(self):
        panel = Dashboard(self.content_frame, self.quiz_engine, self.lang)
        panel.pack(fill=tk.BOTH, expand=True)

    # ══════════════════════════════════════════════════════
    #  ABOUT
    # ══════════════════════════════════════════════════════
    def _show_about(self):
        logo_img = self._get_logo((120, 120))
        panel = AboutPanel(self.content_frame, self.lang, logo_image=logo_img)
        panel.pack(fill=tk.BOTH, expand=True)

    # ══════════════════════════════════════════════════════
    #  SIMULATOR
    # ══════════════════════════════════════════════════════
    def _show_simulator(self):
        """Simulýator saýlaw ekranyny görkezmek — V3 (Howa goranyş oýny) we V2 (Kabina türgenleşik)."""
        self._sim_selector_frame = tk.Frame(self.content_frame, bg=COLORS["bg_primary"])
        self._sim_selector_frame.pack(fill=tk.BOTH, expand=True)

        # ── Ýokarsy: sözbaşy ──
        header = tk.Frame(self._sim_selector_frame, bg=COLORS["bg_primary"])
        header.pack(fill=tk.X, pady=(40, 10))
        tk.Label(
            header, text="FK-2000 SIMULÝATOR",
            font=FONTS["h1"], fg=COLORS["accent"], bg=COLORS["bg_primary"]
        ).pack()
        tk.Label(
            header, text="Türgenleşik görnüşini saýlaň",
            font=FONTS["body_large"], fg=COLORS["text_secondary"], bg=COLORS["bg_primary"]
        ).pack(pady=(4, 0))

        # ── Kartalar konteýneri ──
        cards_frame = tk.Frame(self._sim_selector_frame, bg=COLORS["bg_primary"])
        cards_frame.pack(expand=True)

        # --- V3: Howa Goranyş Oýny ---
        self._create_sim_card(
            cards_frame,
            title="HOWA GORANYŞ SIMULÝASIÝASY",
            subtitle="Interaktiw söweş oýny",
            description=(
                "• Aşgabat kartasynda real howa goranyşy\n"
                "• RLSN / RLSO radar dolandyryşy\n"
                "• Raketa we puşka atyş ulgamy\n"
                "• 10 derejeli kynçylyk\n"
                "• Nyşanlary yzarla we ýok et"
            ),
            icon_text="🎯",
            command=self._launch_simulator_v3,
            col=0
        )

        # --- V2: Kabina Türgenleşigi ---
        self._create_sim_card(
            cards_frame,
            title="KABINA TÜRGENLEŞIGI",
            subtitle="Real prosedura we ssenariýlar",
            description=(
                "• FK-2000 kabina düwmeleri\n"
                "• 3 sany okuw ssenariýasy\n"
                "• Söweş tertibi türgenleşigi\n"
                "• RLSN → RLSO → Atyş prosedurasy\n"
                "• OEO / Lazer / Puşka ulgamlary"
            ),
            icon_text="🎛️",
            command=self._launch_simulator_v2,
            col=1
        )

    def _create_sim_card(self, parent, title, subtitle, description, icon_text, command, col):
        """Simulýator saýlaw kartasyny döretmek."""
        card = tk.Frame(
            parent, bg=COLORS["bg_card"],
            highlightbackground=COLORS["border"], highlightthickness=1,
            padx=30, pady=24
        )
        card.grid(row=0, column=col, padx=24, pady=20, sticky="nsew")

        # Ikon
        tk.Label(
            card, text=icon_text, font=("Segoe UI Emoji", 48),
            bg=COLORS["bg_card"], fg=COLORS["accent"]
        ).pack(pady=(0, 10))

        # Sözbaşy
        tk.Label(
            card, text=title,
            font=FONTS["h2"], fg=COLORS["accent"], bg=COLORS["bg_card"]
        ).pack()

        # Kiçi sözbaşy
        tk.Label(
            card, text=subtitle,
            font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["bg_card"]
        ).pack(pady=(2, 12))

        # Düşündiriş
        tk.Label(
            card, text=description,
            font=FONTS["body"], fg=COLORS["text_primary"], bg=COLORS["bg_card"],
            justify=tk.LEFT, anchor="w"
        ).pack(fill=tk.X, padx=10)

        # Başla düwmesi
        btn = tk.Button(
            card, text="▶  BAŞLA",
            font=FONTS["button"], fg="#000000", bg=COLORS["accent"],
            activebackground=COLORS["accent_dim"], activeforeground="#000000",
            relief=tk.FLAT, cursor="hand2", padx=30, pady=8,
            command=command
        )
        btn.pack(pady=(20, 0))

        # Hover effekti
        def on_enter(e):
            card.config(highlightbackground=COLORS["accent"], highlightthickness=2)
        def on_leave(e):
            card.config(highlightbackground=COLORS["border"], highlightthickness=1)
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)

    def _launch_simulator_v3(self):
        """V3 — Howa Goranyş Simulýasiýasyny başlatmak."""
        self._sim_selector_frame.destroy()
        simulator = FK2000SimulatorV3(self.content_frame, str(self.docs_dir), self.lang)
        simulator.pack(fill=tk.BOTH, expand=True)
        simulator.bind_keys(self.root)

    def _launch_simulator_v2(self):
        """V2 — Kabina Türgenleşigini başlatmak."""
        self._sim_selector_frame.destroy()
        simulator = FK2000SimulatorV2(self.content_frame, str(self.docs_dir), self.lang)
        simulator.pack(fill=tk.BOTH, expand=True)

    # ══════════════════════════════════════════════════════
    #  SKK (Söweş Dolandyryş Kompleksi)
    # ══════════════════════════════════════════════════════
    def _show_skk(self):
        panel = SKKPanel(self.content_frame, self.lang)
        panel.pack(fill=tk.BOTH, expand=True)

    # ══════════════════════════════════════════════════════
    #  BOEVOY MASHYNA (Söweş Maşyny Dolandyryş Paneli)
    # ══════════════════════════════════════════════════════
    def _show_boevoy(self):
        panel = BoevoyMashynPanel(self.content_frame, self.lang)
        panel.pack(fill=tk.BOTH, expand=True)

    # ══════════════════════════════════════════════════════
    #  KABINA PANORAMA (360° görnüş)
    # ══════════════════════════════════════════════════════
    # ══════════════════════════════════════════════════════
    #  UPRAVLENIYE (Dolandyryş Paneli)
    # ══════════════════════════════════════════════════════
    def _show_upravleniye(self):
        panel = UprPanel(self.content_frame, self.lang)
        panel.pack(fill=tk.BOTH, expand=True)

    def _show_cabin_pano(self):
        panel = CabinPanoramaViewer(self.content_frame, self.lang)
        panel.pack(fill=tk.BOTH, expand=True)

    def run(self):
        self.root.mainloop()
