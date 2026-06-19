"""
FK-2000 Bilim Merkezi — Programma barada (About)
==================================================
Dörediji we programma maglumatlary.
Logo suraty MainWindow-dan geçirilýär.
"""

import tkinter as tk
from tkinter import ttk
from app.theme import COLORS, FONTS
from app.i18n import t


class AboutPanel(tk.Frame):
    """Programma we dörediji barada maglumat paneli."""

    def __init__(self, parent, lang="tm", logo_image=None, **kwargs):
        super().__init__(parent, bg=COLORS["bg_primary"], **kwargs)
        self.lang = lang
        self._logo_image = logo_image  # ImageTk.PhotoImage — MainWindow keşinden
        self._build()

    def _build(self):
        for w in self.winfo_children():
            w.destroy()

        # Esasy scrollable container
        canvas = tk.Canvas(self, bg=COLORS["bg_primary"], highlightthickness=0)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=canvas.yview, style="Vertical.TScrollbar")
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.configure(yscrollcommand=scrollbar.set)

        # Content wrapper to center everything
        content_wrapper = tk.Frame(canvas, bg=COLORS["bg_primary"])
        canvas_window = canvas.create_window((0, 0), window=content_wrapper, anchor="nw")
        
        def _on_configure(e):
            # Merkezde saklamak üçin
            canvas.itemconfig(canvas_window, width=e.width)
            canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.bind("<Configure>", _on_configure)
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        # ── Header ─────────────────────────────────────────
        header = tk.Frame(content_wrapper, bg=COLORS["bg_primary"])
        header.pack(fill=tk.X, pady=(40, 20))

        if self._logo_image:
            tk.Label(header, image=self._logo_image, bg=COLORS["bg_primary"]).pack()

        tk.Label(header, text="FK-2000", font=FONTS["sparon"],
                 fg=COLORS["accent"], bg=COLORS["bg_primary"]).pack(pady=(15, 0))
        
        tk.Label(header, text="BILIM MERKEZI", font=("Roboto", 14, "bold"),
                 fg=COLORS["text_muted"], bg=COLORS["bg_primary"]).pack()

        tk.Label(header, text="Version 1.0.0", font=FONTS["small"],
                 fg=COLORS["text_muted"], bg=COLORS["bg_primary"]).pack(pady=5)

        # ── Description Card ───────────────────────────────
        desc_card = tk.Frame(content_wrapper, bg=COLORS["bg_card"], padx=30, pady=25)
        desc_card.pack(padx=60, pady=20, fill=tk.X)
        desc_card.config(highlightbackground=COLORS["border"], highlightthickness=1)
        
        desc_text = t("app_description", self.lang)
        tk.Label(desc_card, text=desc_text, font=FONTS["body"],
                 fg=COLORS["text_primary"], bg=COLORS["bg_card"],
                 wraplength=700, justify=tk.CENTER).pack(expand=True)

        # ── Developer Section ──────────────────────────────
        tk.Label(content_wrapper, text="DÖREDIJI" if self.lang == "tm" else "РАЗРАБОТЧИК", 
                 font=("Roboto", 10, "bold"), fg=COLORS["accent"], bg=COLORS["bg_primary"]).pack(pady=(30, 10))

        dev_card = tk.Frame(content_wrapper, bg=COLORS["bg_card"], padx=40, pady=35)
        dev_card.pack(padx=60, pady=(0, 40), fill=tk.X)
        dev_card.config(highlightbackground=COLORS["accent_dark"], highlightthickness=1)

        # Lieutenant Stars (2 stars as requested)
        tk.Label(dev_card, text="⭐⭐", font=("Segoe UI", 28), 
                 fg=COLORS["accent"], bg=COLORS["bg_card"]).pack()

        tk.Label(dev_card, text=t("dev_name", self.lang),
                 font=("Segoe UI", 22, "bold"), fg="#FFFFFF", bg=COLORS["bg_card"]).pack(pady=(5, 0))

        tk.Label(dev_card, text=t("dev_role", self.lang),
                 font=("Segoe UI", 14), fg=COLORS["accent"], bg=COLORS["bg_card"]).pack()

        # Details Table
        details = tk.Frame(dev_card, bg=COLORS["bg_card"], pady=20)
        details.pack()

        def add_detail(icon, text):
            row = tk.Frame(details, bg=COLORS["bg_card"], pady=3)
            row.pack(fill=tk.X)
            tk.Label(row, text=icon, font=("Segoe UI", 12), fg=COLORS["accent"], bg=COLORS["bg_card"], width=3).pack(side=tk.LEFT)
            tk.Label(row, text=text, font=("Segoe UI", 11), fg=COLORS["text_secondary"], bg=COLORS["bg_card"]).pack(side=tk.LEFT, padx=10)

        add_detail("🏢", t("dev_dept", self.lang))
        add_detail("🎓", t("dev_spec", self.lang))
        add_detail("📅", "2026")

        # ── Footer ────────────────────────────────────────
        tk.Label(content_wrapper, text="© 2026 FK-2000 Bilim Merkezi. Ähli hukuklar goralan.",
                 font=FONTS["small"], fg=COLORS["text_muted"], bg=COLORS["bg_primary"]).pack(pady=(0, 40))

    def refresh(self, lang="tm"):
        self.lang = lang
        self._build()
