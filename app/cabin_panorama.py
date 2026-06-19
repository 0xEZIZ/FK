"""
FK-2000 Kabina Panorama Görkeziji
==================================
360° kabina içini panorama görnüşinde görkezýär.
HEIC suratlary awtomatik PNG-e öwürýär.
Suratlary ulaltmak/kiçeltmek we çepe/saga süýşürmek.
"""

import tkinter as tk
from tkinter import ttk
from pathlib import Path
from PIL import Image, ImageTk
import os
import glob as glob_mod
from app.theme import COLORS, FONTS


class CabinPanoramaViewer(tk.Frame):
    """Kabina içini 360° panorama görnüşinde görkezýän panel."""

    def __init__(self, parent, lang="tm", **kwargs):
        super().__init__(parent, bg=COLORS["bg_primary"], **kwargs)
        self.lang = lang
        self.base_dir = Path(__file__).parent.parent
        self.pano_dir = self.base_dir / "cabinpanorama"
        self.pano_dir.mkdir(parents=True, exist_ok=True)

        self._images: list[ImageTk.PhotoImage] = []
        self._image_files: list[Path] = []
        self._current_index = 0
        self._zoom_level = 1.0
        self._offset_x = 0
        self._offset_y = 0
        self._drag_start_x = 0
        self._drag_start_y = 0
        self._drag_offset_start_x = 0
        self._drag_offset_start_y = 0

        self._auto_convert_heic()
        self._load_images()
        self._build_ui()

    def _auto_convert_heic(self):
        """HEIC faýllary awtomatik PNG-e öwürýär."""
        heic_files = list(self.pano_dir.glob("*.heic")) + list(self.pano_dir.glob("*.HEIC"))
        if not heic_files:
            return

        try:
            from pillow_heif import register_heif_opener
            register_heif_opener()
        except ImportError:
            pass

        for heic_path in heic_files:
            png_path = heic_path.with_suffix(".png")
            if png_path.exists():
                continue
            try:
                img = Image.open(heic_path)
                img.save(png_path, "PNG")
                print(f"[OK] Konwertirlendi: {heic_path.name} → {png_path.name}")
            except Exception as e:
                print(f"[X] Konwertirleme: {heic_path.name}: {e}")

    def _load_images(self):
        """Ähli suratlary ýükleýär."""
        extensions = ["*.png", "*.jpg", "*.jpeg", "*.webp", "*.bmp"]
        self._image_files = []
        for ext in extensions:
            self._image_files.extend(sorted(self.pano_dir.glob(ext)))
        self._image_files = sorted(self._image_files)
        self._images = []

    def _build_ui(self):
        # ── Ýokarky dolandyryş bar ──
        ctrl = tk.Frame(self, bg=COLORS["bg_secondary"], height=48)
        ctrl.pack(fill=tk.X)
        ctrl.pack_propagate(False)

        title = "Kabina Panorama" if self.lang == "tm" else "Панорама кабины"
        tk.Label(ctrl, text=f"🏠  {title}", font=("Segoe UI", 13, "bold"),
                 fg=COLORS["accent"], bg=COLORS["bg_secondary"]).pack(
                 side=tk.LEFT, padx=16, pady=10)

        # Zoom düwmeleri
        btn_style = {
            "font": ("Segoe UI", 11, "bold"),
            "bg": COLORS["bg_card"],
            "fg": COLORS["accent"],
            "cursor": "hand2",
            "padx": 14, "pady": 6,
            "relief": tk.FLAT,
        }

        self._zoom_label = tk.Label(ctrl, text="100%", font=("Consolas", 10),
                                     fg=COLORS["text_secondary"], bg=COLORS["bg_secondary"])
        self._zoom_label.pack(side=tk.RIGHT, padx=8)

        zoom_out = tk.Label(ctrl, text="➖", **btn_style)
        zoom_out.pack(side=tk.RIGHT, padx=2)
        zoom_out.bind("<Button-1>", lambda e: self._zoom(-0.1))

        zoom_in = tk.Label(ctrl, text="➕", **btn_style)
        zoom_in.pack(side=tk.RIGHT, padx=2)
        zoom_in.bind("<Button-1>", lambda e: self._zoom(0.1))

        reset_btn = tk.Label(ctrl, text="🔄  Başky" if self.lang == "tm" else "🔄  Сброс",
                            **btn_style)
        reset_btn.pack(side=tk.RIGHT, padx=2)
        reset_btn.bind("<Button-1>", lambda e: self._reset_view())

        # Surat sany we sanaw
        self._image_index_label = tk.Label(ctrl, text="", font=("Consolas", 10),
                                           fg=COLORS["text_secondary"], bg=COLORS["bg_secondary"])
        self._image_index_label.pack(side=tk.RIGHT, padx=16)

        # ── Esasy görkeziji (Canvas) ──
        self._canvas = tk.Canvas(self, bg="#0A0A0A", highlightthickness=0)
        self._canvas.pack(fill=tk.BOTH, expand=True)

        self._canvas.bind("<Button-4>", lambda e: self._zoom(0.05))
        self._canvas.bind("<Button-5>", lambda e: self._zoom(-0.05))
        self._canvas.bind("<MouseWheel>", self._on_mousewheel)

        self._canvas.bind("<ButtonPress-1>", self._on_drag_start)
        self._canvas.bind("<B1-Motion>", self._on_drag_move)
        self._canvas.bind("<ButtonRelease-1>", self._on_drag_end)

        # Klawiatura bilen geçmek
        self._canvas.bind("<Left>", lambda e: self._prev_image())
        self._canvas.bind("<Right>", lambda e: self._next_image())
        self._canvas.bind("<Escape>", lambda e: self._reset_view())
        self._canvas.focus_set()

        # ── Aşaky nawigasiýa bar ──
        nav = tk.Frame(self, bg=COLORS["bg_secondary"], height=44)
        nav.pack(fill=tk.X)
        nav.pack_propagate(False)

        self._prev_btn = tk.Label(nav, text="◀  Öňki" if self.lang == "tm" else "◀  Назад",
                           font=("Segoe UI", 10, "bold"),
                           bg=COLORS["bg_card"], fg=COLORS["accent"], cursor="hand2",
                           padx=14, pady=6, relief=tk.FLAT)
        self._prev_btn.pack(side=tk.LEFT, padx=16, pady=4)
        self._prev_btn.bind("<Button-1>", lambda e: self._prev_image())

        self._next_btn = tk.Label(nav, text="Indiki  ▶" if self.lang == "tm" else "Вперёд  ▶",
                           font=("Segoe UI", 10, "bold"),
                           bg=COLORS["bg_card"], fg=COLORS["accent"], cursor="hand2",
                           padx=14, pady=6, relief=tk.FLAT)
        self._next_btn.pack(side=tk.RIGHT, padx=16, pady=4)
        self._next_btn.bind("<Button-1>", lambda e: self._next_image())

        # Progress bar
        self._progress = ttk.Progressbar(nav, orient=tk.HORIZONTAL, length=200)
        self._progress.pack(side=tk.BOTTOM, fill=tk.X, padx=8, pady=2)

        self._update_display()

    def _update_display(self):
        total = len(self._image_files)
        if total == 0:
            self._canvas.delete("all")
            msg = "surat yok" if self.lang == "tm" else "нет фото"
            self._canvas.create_text(self._canvas.winfo_width() // 2,
                                     self._canvas.winfo_height() // 2,
                                     text=f"cabinpanorama papkasynda {msg}\nSuratlary HEIC/PNG/JPG görnüşde goýuň",
                                     fill="#666", font=("Segoe UI", 14),
                                     justify=tk.CENTER)
            self._image_index_label.config(text="0 / 0")
            return

        self._image_index_label.config(
            text=f"{self._current_index + 1} / {total}")
        self._progress["maximum"] = total
        self._progress["value"] = self._current_index + 1

        img_path = self._image_files[self._current_index]
        try:
            pil_img = Image.open(img_path)

            cw = self._canvas.winfo_width()
            ch = self._canvas.winfo_height()
            if cw < 10 or ch < 10:
                cw, ch = 800, 600

            iw, ih = pil_img.width, pil_img.height
            base_scale = min(cw / iw, ch / ih)
            scale = base_scale * self._zoom_level

            new_w = int(iw * scale)
            new_h = int(ih * scale)
            pil_img = pil_img.resize((new_w, new_h), Image.Resampling.LANCZOS)

            tk_img = ImageTk.PhotoImage(pil_img)

            self._canvas.delete("all")
            img_x = cw // 2 + self._offset_x
            img_y = ch // 2 + self._offset_y
            self._canvas.create_image(img_x, img_y, image=tk_img, anchor=tk.CENTER)
            self._canvas.image = tk_img

            pct = int(self._zoom_level * 100)
            self._zoom_label.config(text=f"{pct}%")

        except Exception as e:
            self._canvas.delete("all")
            self._canvas.create_text(cw // 2, ch // 2,
                                     text=f"Surat açylmady:\n{e}",
                                     fill="#ff4444", font=("Segoe UI", 12))

    def _zoom(self, delta):
        self._zoom_level = max(0.1, min(10.0, self._zoom_level + delta))
        self._update_display()

    def _on_mousewheel(self, event):
        if event.state & 0x4:  # Ctrl basylan
            self._zoom(0.05 if event.delta > 0 else -0.05)
        else:
            self._offset_y += event.delta // 2
            self._update_display()

    def _on_drag_start(self, event):
        self._drag_start_x = event.x
        self._drag_start_y = event.y
        self._drag_offset_start_x = self._offset_x
        self._drag_offset_start_y = self._offset_y

    def _on_drag_move(self, event):
        dx = event.x - self._drag_start_x
        dy = event.y - self._drag_start_y
        self._offset_x = self._drag_offset_start_x + dx
        self._offset_y = self._drag_offset_start_y + dy
        self._update_display()

    def _on_drag_end(self, event):
        pass

    def _reset_view(self):
        self._zoom_level = 1.0
        self._offset_x = 0
        self._offset_y = 0
        self._update_display()

    def _prev_image(self):
        if len(self._image_files) > 1:
            self._current_index = (self._current_index - 1) % len(self._image_files)
            self._reset_view()

    def _next_image(self):
        if len(self._image_files) > 1:
            self._current_index = (self._current_index + 1) % len(self._image_files)
            self._reset_view()

    def destroy(self):
        super().destroy()
