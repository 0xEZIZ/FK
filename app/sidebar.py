"""
FK-2000 Bilim Merkezi — Gapdal menýu (Sidebar)
================================================
Navigasiýa paneli: bölümler, gözleg, dil saýlama.
"""

import tkinter as tk
from tkinter import ttk
from pathlib import Path
from PIL import Image, ImageTk
from app.theme import COLORS, FONTS, SIZES, NAV_SECTIONS


class Sidebar(tk.Frame):
    """Gapdal navigasiýa paneli."""

    def __init__(self, parent, on_navigate=None, on_search=None, on_lang_toggle=None, **kwargs):
        super().__init__(parent, bg=COLORS["bg_secondary"],
                         width=SIZES["sidebar_width"], **kwargs)
        self.pack_propagate(False)
        self._on_navigate = on_navigate
        self._on_search = on_search
        self._on_lang_toggle = on_lang_toggle
        self._nav_buttons: dict[str, tk.Frame] = {}
        self._current_id = "home"
        self._lang = "tm"
        self._search_debounce_id = None  # Debounce üçin timer ID
        self._setup_ui()

    def _setup_ui(self):
        # ── Logo / Başlyk ─────────────────────────────────
        header = tk.Frame(self, bg=COLORS["bg_secondary"])
        header.pack(fill=tk.X, pady=(20, 15))

        try:
            import sys
            if getattr(sys, 'frozen', False):
                base_path = Path(sys._MEIPASS)
            else:
                base_path = Path(__file__).parent.parent
                
            img_path = base_path / "sidebarsurat.png"
            if img_path.exists():
                img = Image.open(img_path)
                # Aspect ratio saklap ulaltmak
                img.thumbnail((220, 220), Image.Resampling.LANCZOS)
                self.sidebar_img = ImageTk.PhotoImage(img)
                
                logo_label = tk.Label(header, image=self.sidebar_img, bg=COLORS["bg_secondary"])
                logo_label.pack(pady=(0, 10))
        except Exception as e:
            print(f"Sidebar suraty ýüklenip bilinmedi: {e}")

        tk.Label(
            header, text="FK-2000", font=FONTS["sparon"],
            fg=COLORS["accent"], bg=COLORS["bg_secondary"],
        ).pack(pady=(0, 0))

        tk.Label(
            header, text="BILIM MERKEZI", font=("Roboto", 10, "bold"),
            fg=COLORS["text_muted"], bg=COLORS["bg_secondary"],
            anchor="center",
        ).pack(pady=(2, 5))

        # ── Çyzyk ─────────────────────────────────────────
        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=12)

        # ── Gözleg ────────────────────────────────────────
        search_frame = tk.Frame(self, bg=COLORS["bg_secondary"])
        search_frame.pack(fill=tk.X, padx=12, pady=10)

        # Gözleg konteyner - harby stil
        search_container = tk.Frame(
            search_frame,
            bg=COLORS["bg_card"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["accent"]
        )
        search_container.pack(fill=tk.X)

        # Gözleg ikony - harby ýaşyl
        search_icon = tk.Label(
            search_container,
            text="🔍",
            font=("Segoe UI Emoji", 14),
            fg="#9ACD32",  # Haki ýaşyl - highlight bilen deň
            bg=COLORS["bg_card"],
            width=3
        )
        search_icon.pack(side=tk.LEFT, padx=(4, 0))

        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            search_container,
            textvariable=self.search_var,
            bg=COLORS["bg_card"],
            fg=COLORS["text_primary"],
            insertbackground="#9ACD32",  # Kursor hem haki ýaşyl
            font=("Segoe UI", 11),
            relief=tk.FLAT,
            highlightthickness=0,
            borderwidth=0,
        )
        self.search_entry.pack(fill=tk.BOTH, expand=True, side=tk.LEFT, ipady=6, padx=(0, 8))
        self.search_entry.insert(0, "Gözleg...")
        self.search_entry.config(fg=COLORS["text_muted"])
        self.search_entry.bind("<FocusIn>", self._on_search_focus_in)
        self.search_entry.bind("<FocusOut>", self._on_search_focus_out)
        self.search_entry.bind("<KeyRelease>", self._on_search_key)
        self.search_entry.bind("<Return>", self._on_search_enter)

        # Hover effekti
        def on_search_hover(entering):
            if entering:
                search_container.config(highlightbackground=COLORS["accent"])
            else:
                search_container.config(highlightbackground=COLORS["border"])

        search_container.bind("<Enter>", lambda e: on_search_hover(True))
        search_container.bind("<Leave>", lambda e: on_search_hover(False))
        search_icon.bind("<Enter>", lambda e: on_search_hover(True))
        search_icon.bind("<Leave>", lambda e: on_search_hover(False))
        self.search_entry.bind("<Enter>", lambda e: on_search_hover(True))
        self.search_entry.bind("<Leave>", lambda e: on_search_hover(False))

        # ── Çyzyk ─────────────────────────────────────────
        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=12)

        # ── Aşaky panel: Dil saýlama ─────────────────────
        # Scrollable area aşakda gysylmaz ýaly dil panelini öňünden pack edýäris
        bottom = tk.Frame(self, bg=COLORS["bg_secondary"])
        bottom.pack(fill=tk.X, side=tk.BOTTOM, pady=8, padx=12)

        tk.Frame(self, bg=COLORS["border"], height=1).pack(
            fill=tk.X, padx=12, side=tk.BOTTOM)

        self.lang_btn = tk.Label(
            bottom, text="🌐 Русский", font=FONTS["small"],
            fg=COLORS["text_secondary"], bg=COLORS["bg_card"],
            cursor="hand2", padx=12, pady=6,
        )
        self.lang_btn.pack(fill=tk.X, pady=4)
        self.lang_btn.bind("<Button-1>", self._toggle_lang)
        self.lang_btn.bind("<Enter>",
                           lambda e: self.lang_btn.config(bg=COLORS["bg_hover"]))
        self.lang_btn.bind("<Leave>",
                           lambda e: self.lang_btn.config(bg=COLORS["bg_card"]))

        # ── Navigasiýa elementleri ────────────────────────
        # Iň soňunda expand=True bolup pack edilýär, ortadaky ähli boşlugy eýelär
        self.nav_frame = tk.Frame(self, bg=COLORS["bg_secondary"])
        self.nav_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=4)

        # Scrollbar goşuldy we Canvas-dan öň pack edilmeli
        self.scrollbar = ttk.Scrollbar(self.nav_frame, orient=tk.VERTICAL, style="Sidebar.Vertical.TScrollbar")
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Scrollable area
        self.nav_canvas = tk.Canvas(
            self.nav_frame, bg=COLORS["bg_secondary"],
            highlightthickness=0, borderwidth=0, yscrollincrement=20,
            yscrollcommand=self.scrollbar.set
        )
        self.scrollbar.config(command=self.nav_canvas.yview)
        self.nav_inner = tk.Frame(self.nav_canvas, bg=COLORS["bg_secondary"])

        # Canvas scrollbar-dan galan ýerleri eýelär
        self.nav_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.nav_window = self.nav_canvas.create_window((0, 0), window=self.nav_inner, anchor="nw")
        self.nav_inner.bind("<Configure>",
                            lambda e: self.nav_canvas.configure(scrollregion=self.nav_canvas.bbox("all")))
        self.nav_canvas.bind("<Configure>",
                             lambda e: self.nav_canvas.itemconfig(self.nav_window, width=e.width))

        self._build_nav_items()

        # MouseWheel wakalaryny tutuş panele baglaýarys
        self._bind_mousewheel(self)

    def _bind_mousewheel(self, widget):
        """MouseWheel wakasyny canvas-a baglaýar (Entry/Text bolmasa)."""
        if not isinstance(widget, (tk.Entry, tk.Text)):
            widget.bind("<MouseWheel>", self._on_mousewheel)
        for child in widget.winfo_children():
            self._bind_mousewheel(child)

    def _on_mousewheel(self, event):
        """Touchpad we standart syçanjyk tigirjigi üçin ýumşak scroll."""
        delta = event.delta
        if delta == 0:
            return
        if abs(delta) >= 120:
            units = int(-1 * (delta / 120) * 2)
        else:
            units = -1 if delta > 0 else 1
        self.nav_canvas.yview_scroll(units, "units")

    def _build_nav_items(self):
        """Navigasiýa elementlerini gurýar."""
        for widget in self.nav_inner.winfo_children():
            widget.destroy()
        self._nav_buttons.clear()

        for item in NAV_SECTIONS:
            if item.get("type") == "divider":
                tk.Frame(self.nav_inner, bg=COLORS["border"],
                         height=1).pack(fill=tk.X, padx=16, pady=6)
                continue

            item_id = item["id"]
            label_key = f"label_{self._lang}"
            label = item.get(label_key, item.get("label_tm", ""))
            icon = item.get("icon", "")

            btn = tk.Frame(self.nav_inner, bg=COLORS["bg_secondary"],
                           cursor="hand2", height=36)
            btn.pack(fill=tk.X, padx=8, pady=1)
            btn.pack_propagate(False)

            icon_lbl = tk.Label(
                btn, text=icon, font=("Segoe UI Emoji", 12) if self._lang == "tm" else ("Segoe UI Emoji", 12),
                fg=COLORS["accent"], bg=COLORS["bg_secondary"],
                width=3, anchor="center"
            )
            icon_lbl.pack(side=tk.LEFT, padx=(8, 0))

            lbl = tk.Label(
                btn, text=label, font=FONTS["nav"],
                fg=COLORS["text_secondary"], bg=COLORS["bg_secondary"],
                anchor="w", padx=4,
            )
            lbl.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

            # Hover effektleri (MouseWheel-i bolsa _bind_mousewheel awtomatik baglar)
            for widget in (btn, icon_lbl, lbl):
                widget.bind("<Enter>", lambda e, b=btn, i=icon_lbl, l=lbl, iid=item_id:
                            self._on_hover(b, i, l, iid, True))
                widget.bind("<Leave>", lambda e, b=btn, i=icon_lbl, l=lbl, iid=item_id:
                            self._on_hover(b, i, l, iid, False))
                widget.bind("<Button-1>", lambda e, iid=item_id:
                            self._on_click(iid))

            self._nav_buttons[item_id] = {"frame": btn, "icon": icon_lbl, "label": lbl}

        # Täze navigasiýa elementleri üçin MouseWheel baglanyşygyny täzele
        self._bind_mousewheel(self.nav_inner)

        # Ilkinji elementi saýla
        self._highlight("home")

    def _on_hover(self, btn, icon, lbl, item_id, entering):
        if item_id == self._current_id:
            return
        if entering:
            btn.config(bg=COLORS["bg_hover"])
            icon.config(bg=COLORS["bg_hover"])
            lbl.config(bg=COLORS["bg_hover"], fg=COLORS["text_primary"])
        else:
            btn.config(bg=COLORS["bg_secondary"])
            icon.config(bg=COLORS["bg_secondary"])
            lbl.config(bg=COLORS["bg_secondary"], fg=COLORS["text_secondary"])

    def _on_click(self, item_id):
        self._current_id = item_id
        self._highlight(item_id)

        # Gözleg meýdanyny arassala we focus-dan aýyr
        self.search_var.set("")
        self._on_search_focus_out(None)
        self.search_entry.selection_clear()
        # Focus-y başga ýere geçir (sidebar-a)
        self.focus_set()

        if self._on_navigate:
            self._on_navigate(item_id)

    def _highlight(self, item_id):
        """Saýlanan elementi belleýär."""
        for iid, widgets in self._nav_buttons.items():
            if iid == item_id:
                widgets["frame"].config(bg=COLORS["bg_selected"])
                widgets["icon"].config(bg=COLORS["bg_selected"], fg=COLORS["success"])
                widgets["label"].config(
                    bg=COLORS["bg_selected"],
                    fg=COLORS["accent"],
                    font=FONTS["nav_active"],
                )
            else:
                widgets["frame"].config(bg=COLORS["bg_secondary"])
                widgets["icon"].config(bg=COLORS["bg_secondary"], fg=COLORS["accent"])
                widgets["label"].config(
                    bg=COLORS["bg_secondary"],
                    fg=COLORS["text_secondary"],
                    font=FONTS["nav"],
                )

    @property
    def _search_placeholder(self) -> str:
        return "Поиск..." if self._lang == "ru" else "Gözleg..."

    def _on_search_focus_in(self, event):
        if self.search_var.get() in ("Gözleg...", "Поиск..."):
            self.search_entry.delete(0, tk.END)
            self.search_entry.config(fg=COLORS["text_primary"])

    def _on_search_focus_out(self, event):
        if not self.search_var.get().strip():
            self.search_entry.delete(0, tk.END)
            self.search_entry.insert(0, self._search_placeholder)
            self.search_entry.config(fg=COLORS["text_muted"])

    def _on_search_key(self, event):
        """Her düwme basylmada 400ms debounce bilen gözleg."""
        query = self.search_var.get().strip()
        if query in ("Gözleg...", "Поиск...") or not query:
            return
        # Öňki timer-i ýatyr
        if self._search_debounce_id is not None:
            self.after_cancel(self._search_debounce_id)
            self._search_debounce_id = None
        # 400ms soňra gözleg geçir
        if self._on_search and len(query) >= 2:
            self._search_debounce_id = self.after(
                400, lambda: self._execute_search(query))

    def _on_search_enter(self, event):
        """Enter basylsa derrew gözle (debounce-syz)."""
        query = self.search_var.get().strip()
        if query in ("Gözleg...", "Поиск...") or len(query) < 2:
            return
        if self._search_debounce_id is not None:
            self.after_cancel(self._search_debounce_id)
            self._search_debounce_id = None
        self._execute_search(query)

    def _execute_search(self, query):
        """Gözlegi ýerine ýetirýär."""
        self._search_debounce_id = None
        if self._on_search:
            self._on_search(query)

    def _toggle_lang(self, event=None):
        self._lang = "ru" if self._lang == "tm" else "tm"
        toggle_text = "🌐 Türkmençe" if self._lang == "ru" else "🌐 Русский"
        self.lang_btn.config(text=toggle_text)
        # Gözleg placeholder-ini täzele
        current_text = self.search_var.get().strip()
        if current_text in ("Gözleg...", "Поиск...", ""):
            self.search_entry.delete(0, tk.END)
            self.search_entry.insert(0, self._search_placeholder)
            self.search_entry.config(fg=COLORS["text_muted"])
        self._build_nav_items()
        self._highlight(self._current_id)
        if self._on_lang_toggle:
            self._on_lang_toggle(self._lang)

    @property
    def current_lang(self) -> str:
        return self._lang

    def set_active(self, item_id: str):
        self._current_id = item_id
        self._highlight(item_id)
