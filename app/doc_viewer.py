"""
FK-2000 Bilim Merkezi — Markdown Document Viewer
=================================================
Tkinter Text widgetinde Markdown faýllary suratlar bilen görkezýär.
Premium okamak tejribesi: arassa typografiýa, surat merkezleme,
tablisa stilizasiýasy, we professional formatlaýyş.

Performance: Suratlar deferred (yza goýlan) usulda ýüklenýär —
UI hiç haçan doňmaýar.
"""

import os
import re
import tkinter as tk
from tkinter import ttk
from pathlib import Path
from PIL import Image, ImageTk
from app.theme import COLORS, FONTS

# ── Hemişelik sabitler ────────────────────────────────────────
_MAX_IMAGE_CACHE = 80       # Iň köp keşlenýän surat sany
_IMAGE_LOAD_DELAY_MS = 4    # Suratlar arasy garaşma (ms)
_MAX_IMG_WIDTH = 680
_MAX_IMG_HEIGHT = 600
_MAX_CONTENT_WIDTH = 850    # Mazmun sütüniniň iň uly giňligi (px)
_MIN_PADX = 32              # Iň kiçi gapdal boşluk
_UNSUPPORTED_EXTS = ('.x-wmf', '.wmf', '.emf')


class DocViewer(tk.Frame):
    """Markdown faýllaryny okalýan görnüşde görkezýän widget."""

    # ── Gurujy ────────────────────────────────────────────────
    def __init__(self, parent, docs_dir: str, **kwargs):
        super().__init__(parent, bg=COLORS["bg_primary"], **kwargs)
        self._docs_dir = Path(docs_dir)
        self._images: list = []            # GC-den goramak üçin referensler
        self._image_cache: dict = {}       # Faýl ýoly → ImageTk keşi
        self._file_cache: dict = {}        # Faýl ady → mazmun keşi
        self._render_gen: int = 0          # Render nesli (stale cancel üçin)
        self._deferred_queue: list = []    # Yza goýlan surat ýükleme nobaty
        self._deferred_after_id = None     # after() ID-si
        self._setup_ui()
        self._setup_tags()

    # ── docs_dir property — üýtgände keş arassalanýar ────────
    @property
    def docs_dir(self) -> Path:
        return self._docs_dir

    @docs_dir.setter
    def docs_dir(self, value):
        new_path = Path(value) if not isinstance(value, Path) else value
        if new_path != self._docs_dir:
            self._docs_dir = new_path
            self._file_cache.clear()

    # ── UI gurluşy ────────────────────────────────────────────
    def _setup_ui(self):
        container = tk.Frame(self, bg=COLORS["bg_primary"])
        container.pack(fill=tk.BOTH, expand=True)

        self.scrollbar = ttk.Scrollbar(
            container, orient=tk.VERTICAL,
            style="Vertical.TScrollbar"
        )
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.text = tk.Text(
            container,
            wrap=tk.WORD,
            bg=COLORS["bg_primary"],
            fg=COLORS["text_primary"],
            font=("Segoe UI", 14),  # Has uly font
            padx=_MIN_PADX, pady=40,  # Has giň padding
            relief=tk.FLAT,
            cursor="arrow",
            selectbackground=COLORS["accent_dark"],
            selectforeground=COLORS["accent"],
            spacing1=3, spacing2=2, spacing3=5,  # Has giň setir aralygy
            yscrollcommand=self.scrollbar.set,
            state=tk.DISABLED,
            highlightthickness=0,
            borderwidth=0,
        )
        self.text.pack(fill=tk.BOTH, expand=True)
        self.scrollbar.config(command=self.text.yview)

        # Penjire ölçegi üýtgände mazmuny ortada sakla
        self.text.bind("<Configure>", self._on_text_configure)

        # Mouse wheel scroll
        self.text.bind("<MouseWheel>", self._on_mousewheel)
        self.text.bind("<Button-4>", lambda e: self.text.yview_scroll(-3, "units"))
        self.text.bind("<Button-5>", lambda e: self.text.yview_scroll(3, "units"))

    def _on_mousewheel(self, event):
        self.text.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_text_configure(self, event):
        """Penjire ölçegi üýtgände padx-i sazlaýar — mazmun hemişe ortada."""
        widget_width = event.width
        if widget_width > _MAX_CONTENT_WIDTH + _MIN_PADX * 2:
            new_padx = (widget_width - _MAX_CONTENT_WIDTH) // 2
        else:
            new_padx = _MIN_PADX
        self.text.config(padx=new_padx)

    # ── Tekst taglary ─────────────────────────────────────────
    def _setup_tags(self):
        """Premium Markdown rendering — ChatGPT ýaly professional formatlaýyş."""
        t = self.text.tag_configure

        # ═══ GÖZLEG HIGHLIGHT — Harby haki reňk ═══
        t("search_highlight", background="#9ACD32", foreground="#000000",
          font=("Segoe UI", 14, "bold"), relief=tk.RAISED, borderwidth=1)

        # ═══ SÖZBAŞYLAR — Modern we aýdyň ═══
        # H1 — Esasy başlyk (uly, ortada, glow effekti)
        t("h1", font=("Segoe UI", 28, "bold"),
          foreground=COLORS["accent"], spacing1=32, spacing3=20,
          justify=tk.CENTER)

        # H2 — Bölüm başlygy (ortada, underline effekti)
        t("h2", font=("Segoe UI", 22, "bold"),
          foreground=COLORS["accent"], spacing1=28, spacing3=16,
          justify=tk.CENTER)

        # H3 — Alt bölüm (çepde, accent reňk)
        t("h3", font=("Segoe UI", 18, "bold"),
          foreground=COLORS["accent_dim"], spacing1=24, spacing3=12,
          lmargin1=8)

        # H4 — Kiçi başlyk
        t("h4", font=("Segoe UI Semibold", 15),
          foreground=COLORS["text_heading"], spacing1=20, spacing3=10,
          lmargin1=8)

        # ═══ TEKST — Okamagy ýakymly ═══
        # Adaty tekst — has uly we aýdyň
        t("body", font=("Segoe UI", 14),
          foreground=COLORS["text_primary"],
          spacing1=4, spacing3=4, lmargin1=12, lmargin2=12)

        # Paragraph — has giň aralyk
        t("body_paragraph", font=("Segoe UI", 14),
          foreground=COLORS["text_primary"],
          spacing1=8, spacing3=12, lmargin1=12, lmargin2=12, wrap=tk.WORD)

        # Bold — has ýagty
        t("bold", font=("Segoe UI", 14, "bold"),
          foreground="#FFFFFF")

        # Italic — ýumşak reňk
        t("italic", font=("Segoe UI", 14, "italic"),
          foreground=COLORS["text_secondary"])

        # Highlight — möhüm tekst üçin
        t("highlight", font=("Segoe UI", 14, "bold"),
          foreground=COLORS["accent"], background=COLORS["accent_dark"])

        # ═══ SANAWLAR — Wizual çekiji ═══
        # Esasy bullet
        t("bullet", font=("Segoe UI", 14),
          foreground=COLORS["text_primary"],
          lmargin1=32, lmargin2=52, spacing1=5, spacing3=5)

        # Nested bullet
        t("bullet2", font=("Segoe UI", 13),
          foreground=COLORS["text_secondary"],
          lmargin1=60, lmargin2=80, spacing1=4, spacing3=4)

        # Harp sanaw (a, b, ç)
        t("bullet_letter", font=("Segoe UI", 14),
          foreground=COLORS["text_primary"],
          lmargin1=44, lmargin2=64, spacing1=5, spacing3=5)

        # Sanly sanaw
        t("numbered", font=("Segoe UI", 14),
          foreground=COLORS["text_primary"],
          lmargin1=32, lmargin2=52, spacing1=5, spacing3=5)

        # ═══ KOD BLOGY — Terminal stilinde ═══
        t("code_block", font=("Consolas", 13),
          foreground=COLORS["radar_green"], background="#0D1117",
          spacing1=12, spacing3=12, lmargin1=24, lmargin2=24, rmargin=24,
          borderwidth=1, relief=tk.SOLID)

        # Inline kod
        t("code_inline", font=("Consolas", 13),
          foreground=COLORS["radar_green"], background=COLORS["bg_card"])

        # ═══ BÖLÜJI ÇYZYK — Ýumşak ═══
        t("hr", font=("Consolas", 8),
          foreground=COLORS["border"], spacing1=8, spacing3=8,
          justify=tk.CENTER)

        # ═══ TABLISA — Professional dashboard stili ═══
        # Başlyk setiri — accent fon, uly we bold
        t("table_header", font=("Segoe UI", 13, "bold"),
          foreground="#FFFFFF", background=COLORS["accent_dark"],
          spacing1=4, spacing3=4, lmargin1=24, lmargin2=24)

        # Jübüt setir — ýumşak gara fon, giň padding
        t("table_row_even", font=("Segoe UI", 13),
          foreground=COLORS["text_primary"], background=COLORS["bg_card"],
          spacing1=3, spacing3=3, lmargin1=24, lmargin2=24)

        # Täk setir — has garaňky fon (zebra effekt)
        t("table_row_odd", font=("Segoe UI", 13),
          foreground=COLORS["text_primary"], background="#13151A",
          spacing1=3, spacing3=3, lmargin1=24, lmargin2=24)

        # Tablisa bölüji çyzyk — ýumşak
        t("table_divider", font=("Consolas", 7),
          foreground=COLORS["border"], spacing1=0, spacing3=0,
          lmargin1=24, justify=tk.CENTER)

        # ═══ SURAT — Ortada we caption bilen ═══
        t("image_caption", font=("Segoe UI", 12, "italic"),
          foreground=COLORS["text_muted"], justify=tk.CENTER,
          spacing1=4, spacing3=20)

        t("center", justify=tk.CENTER)

        # ═══ ÝÖRITE ELEMENTLER ═══
        # Boşluk
        t("spacer", font=("Segoe UI", 6), spacing1=0, spacing3=0)

        # Bölüm belgisi
        t("section_number", font=("Segoe UI", 20, "bold"),
          foreground=COLORS["accent"], spacing1=24, spacing3=8,
          justify=tk.CENTER)

        # Blockquote — sitata üçin
        t("blockquote", font=("Segoe UI", 14, "italic"),
          foreground=COLORS["text_secondary"], background=COLORS["bg_card"],
          lmargin1=32, lmargin2=32, rmargin=32,
          spacing1=12, spacing3=12, borderwidth=0)

        # Warning / Info box
        t("info_box", font=("Segoe UI", 13),
          foreground=COLORS["text_primary"], background=COLORS["accent_dark"],
          lmargin1=20, lmargin2=20, rmargin=20,
          spacing1=10, spacing3=10)

        t("warning_box", font=("Segoe UI", 13),
          foreground="#FFD700", background="#2D2410",
          lmargin1=20, lmargin2=20, rmargin=20,
          spacing1=10, spacing3=10)

    # ══════════════════════════════════════════════════════════
    #  Faýl ýüklemek
    # ══════════════════════════════════════════════════════════
    def load_file(self, filename: str):
        """Markdown faýlyny ýükleýär we görkezýär."""
        self._cancel_deferred()
        # Highlight aýyrmaýarys - diňe navigasiýada aýrylýar
        filepath = self._docs_dir / filename
        if not filepath.exists():
            self._show_empty(f"Faýl tapylmady: {filename}")
            return

        cache_key = str(filepath)
        if cache_key in self._file_cache:
            content = self._file_cache[cache_key]
        else:
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                self._file_cache[cache_key] = content
            except Exception as e:
                self._show_empty(f"Faýl okap bolmady: {e}")
                return

        self._render_markdown(content)

    def load_text(self, markdown_text: str):
        """Markdown tekstini görkezýär."""
        self._cancel_deferred()
        # Highlight aýyrmaýarys - diňe navigasiýada aýrylýar
        self._render_markdown(markdown_text)

    def _show_empty(self, msg: str):
        self.text.config(state=tk.NORMAL)
        self.text.delete("1.0", tk.END)
        self.text.insert(tk.END, f"\n\n  {msg}\n", "body")
        self.text.config(state=tk.DISABLED)

    # ══════════════════════════════════════════════════════════
    #  Deferred surat ýüklemäni ýatyr
    # ══════════════════════════════════════════════════════════
    def _cancel_deferred(self):
        """Bar bolan deferred surat ýüklemelerini ýatyrýar."""
        self._render_gen += 1
        if self._deferred_after_id is not None:
            self.after_cancel(self._deferred_after_id)
            self._deferred_after_id = None
        self._deferred_queue.clear()

    # ══════════════════════════════════════════════════════════
    #  Esasy Markdown renderer
    # ══════════════════════════════════════════════════════════
    def _render_markdown(self, content: str):
        """Markdown tekstini premium görnüşde render edýär.

        Tekst synchron ýüklenýär (çalt), suratlar deferred
        usulda ýüklenýär (UI doňmaýar).
        """
        gen = self._render_gen
        self.text.config(state=tk.NORMAL)
        self.text.delete("1.0", tk.END)
        self._images.clear()
        self._deferred_queue.clear()

        content = content.replace('\r\n', '\n').replace('\r', '\n')
        lines = content.split('\n')

        in_code_block = False
        table_rows: list[list[str]] = []
        i = 0
        prev_was_hr = False
        prev_was_empty = False
        img_counter = 0

        while i < len(lines):
            line = lines[i]

            # ── Kod blogy ─────────────────────────────
            if line.strip().startswith('```'):
                self._flush_table(table_rows)
                table_rows.clear()
                in_code_block = not in_code_block
                if in_code_block:
                    self.text.insert(tk.END, "\n", "spacer")
                else:
                    self.text.insert(tk.END, "\n", "spacer")
                i += 1
                continue

            if in_code_block:
                self.text.insert(tk.END, line + "\n", "code_block")
                i += 1
                continue

            stripped = line.strip()

            # ── Boş setir ─────────────────────────────
            if not stripped:
                if table_rows:
                    self._flush_table(table_rows)
                    table_rows.clear()
                # Diňe bir boş setir goýmak (köp boş setir bolmaz)
                if not prev_was_empty and not prev_was_hr:
                    self.text.insert(tk.END, "\n", "spacer")
                prev_was_empty = True
                i += 1
                continue

            prev_was_empty = False

            # ── Bölüji çyzyk ──────────────────────────
            if stripped in ('---', '***', '___'):
                if table_rows:
                    self._flush_table(table_rows)
                    table_rows.clear()
                if not prev_was_hr:
                    # Indiki setire seret: eger header bolsa — diňe boşluk goý
                    next_is_header = False
                    for j in range(i + 1, min(i + 4, len(lines))):
                        ns = lines[j].strip()
                        if ns:
                            next_is_header = ns.startswith('#')
                            break
                    if next_is_header:
                        # Header-den öň — diňe boşluk, çyzyk hökman däl
                        self.text.insert(tk.END, "\n\n", "spacer")
                    else:
                        # Adaty bölüji — ýumşak çyzyk
                        self.text.insert(tk.END, "\n", "spacer")
                        self.text.insert(tk.END, "─" * 40 + "\n", "hr")
                        self.text.insert(tk.END, "\n", "spacer")
                prev_was_hr = True
                i += 1
                continue

            prev_was_hr = False

            # ── Sözbaşylar (tertip möhüm: #### → ### → ## → #) ──
            if stripped.startswith('#### '):
                if table_rows:
                    self._flush_table(table_rows)
                    table_rows.clear()
                self.text.insert(tk.END, stripped[5:] + "\n", "h4")
                i += 1
                continue

            if stripped.startswith('### '):
                if table_rows:
                    self._flush_table(table_rows)
                    table_rows.clear()
                self.text.insert(tk.END, stripped[4:] + "\n", "h3")
                i += 1
                continue

            if stripped.startswith('## '):
                if table_rows:
                    self._flush_table(table_rows)
                    table_rows.clear()
                self.text.insert(tk.END, "\n", "spacer")
                self.text.insert(tk.END, stripped[3:] + "\n", "h2")
                # H2 aşagyna ýumşak çyzyk
                self.text.insert(tk.END, "─" * 30 + "\n", "hr")
                i += 1
                continue

            if stripped.startswith('# '):
                if table_rows:
                    self._flush_table(table_rows)
                    table_rows.clear()
                self.text.insert(tk.END, "\n", "spacer")
                self.text.insert(tk.END, stripped[2:] + "\n", "h1")
                self.text.insert(tk.END, "═" * 40 + "\n", "hr")
                i += 1
                continue

            # ── ① ② ③ ýaly nyşanlar — kiçi başlyk hökmünde ──
            if re.match(r'^[①②③④⑤⑥⑦⑧⑨⑩]\s+', stripped):
                if table_rows:
                    self._flush_table(table_rows)
                    table_rows.clear()
                # Nyşany aýyryp, tekstini almak
                text = re.sub(r'^[①②③④⑤⑥⑦⑧⑨⑩]\s+', '', stripped)
                self.text.insert(tk.END, f"\n▸  {text}\n", "h3")
                i += 1
                continue

            # ── Surat (deferred ýüklenýär) ────────────
            img_match = re.match(r'!\[([^\]]*)\]\(([^)]+)\)', stripped)
            if img_match:
                if table_rows:
                    self._flush_table(table_rows)
                    table_rows.clear()
                alt_text = img_match.group(1)
                img_path_str = img_match.group(2)

                # Eger alt_text "Surat" bolsa, has düşnükli tekst goşmak
                if alt_text.lower() in ('surat', 'image', 'img', ''):
                    # Faýl adyndan düşnükli at döretmek
                    filename = img_path_str.split('/')[-1].replace('.png', '').replace('.jpg', '').replace('.jpeg', '')
                    alt_text = f"Surat {img_counter + 1}"

                self._queue_deferred_image(img_path_str, alt_text, img_counter)
                img_counter += 1
                i += 1
                continue

            # ── Tablisa ───────────────────────────────
            if '|' in stripped and stripped.startswith('|'):
                cells = [c.strip() for c in stripped.split('|')[1:-1]]
                if all(c.replace('-', '').replace(':', '').strip() == '' for c in cells):
                    i += 1
                    continue
                table_rows.append(cells)
                i += 1
                continue
            else:
                if table_rows:
                    self._flush_table(table_rows)
                    table_rows.clear()

            # ── Ýalňyz san = bölüm belgisi ───────────
            if re.match(r'^\d{1,2}$', stripped):
                if i + 1 < len(lines) and lines[i + 1].strip():
                    next_line = lines[i + 1].strip()
                    if not next_line.startswith(('|', '!', '#', '---')):
                        # Bölüm + başlyk
                        self.text.insert(tk.END, f"\n{stripped}.  {next_line}\n", "h2")
                        i += 2
                        continue
                # Ýalňyz san — adaty tekst hökmünde (artefakt bolmagy mümkin)
                self._insert_formatted_text(stripped + "\n", "body")
                i += 1
                continue

            # ── Uly harplar bilen ýazylan başlyklar (ESASY TEHNIKI GÖRKEZIJILER) ──
            if stripped.isupper() and len(stripped) > 8 and len(stripped) < 80:
                if table_rows:
                    self._flush_table(table_rows)
                    table_rows.clear()
                # Uly harplar — möhüm başlyk
                self.text.insert(tk.END, f"\n{stripped}\n", "h2")
                i += 1
                continue

            # ── Alt bölüm belgileri (3.1, 3.4.1 görnüşli) ──
            sub_match = re.match(r'^(\d+\.\d+(?:\.\d+)?)\s+(.*)', stripped)
            if sub_match:
                num = sub_match.group(1)
                title = sub_match.group(2)
                if title:
                    # Alt bölüm — icon bilen
                    self.text.insert(tk.END, f"\n▸  {num}  {title}\n", "h3")
                else:
                    self.text.insert(tk.END, f"\n▸  {num}\n", "h4")
                i += 1
                continue

            # ── Harplar bilen başlaýan sanawlar (a), b), ç), а), б)) ──
            letter_match = re.match(r'^([a-zçşäöüýžа-яё])\)\s*(.*)', stripped)
            if letter_match:
                letter = letter_match.group(1)
                text = letter_match.group(2)
                # Harp sanaw — has aýdyň
                self.text.insert(tk.END, f"      {letter})  {text}\n", "bullet_letter")
                i += 1
                continue

            # ── Blockquote (> tekst) ─────────────────
            if stripped.startswith('> '):
                quote_text = stripped[2:]
                self.text.insert(tk.END, f"  │  {quote_text}\n", "blockquote")
                i += 1
                continue

            # ── Sanaw (bullet) ────────────────────────
            bullet_match = re.match(r'^(\s*)[-*+]\s+(.+)', line)
            if bullet_match:
                indent = len(bullet_match.group(1))
                text = bullet_match.group(2)
                if indent >= 4:
                    self.text.insert(tk.END, f"        ◦  {text}\n", "bullet2")
                elif indent >= 2:
                    self.text.insert(tk.END, f"      ◦  {text}\n", "bullet2")
                else:
                    # Esasy bullet — has gyzykly nyşan
                    self.text.insert(tk.END, f"   ▸  {text}\n", "bullet")
                i += 1
                continue

            # ── Sanly sanaw ───────────────────────────
            num_match = re.match(r'^(\s*)\d+[.)]\s+(.+)', line)
            if num_match:
                text = num_match.group(2)
                num = re.match(r'^(\s*)(\d+)', line).group(2)
                self.text.insert(tk.END, f"   {num}.  {text}\n", "numbered")
                i += 1
                continue

            # ── Adaty tekst (paragraph) ───────────────
            tag = "body_paragraph" if len(stripped) > 100 else "body"
            self._insert_formatted_text(stripped + "\n", tag)
            i += 1

        # Soňky tablisa bar bolsa bitir
        if table_rows:
            self._flush_table(table_rows)

        self.text.config(state=tk.DISABLED)
        self.text.yview_moveto(0)

        # Deferred suratlary ýükläp başla
        if self._deferred_queue:
            self._deferred_after_id = self.after(
                _IMAGE_LOAD_DELAY_MS,
                lambda: self._process_deferred(0, gen))

    # ══════════════════════════════════════════════════════════
    #  Deferred surat ýükleme ulgamy
    # ══════════════════════════════════════════════════════════
    def _queue_deferred_image(self, img_path_str: str, alt_text: str, idx: int):
        """Surat üçin placeholder goýýar we nobata goşýar."""
        mark_name = f"_img_{idx}"
        self.text.insert(tk.END, "\n", "center")
        self.text.mark_set(mark_name, "end-1c")
        self.text.mark_gravity(mark_name, tk.LEFT)
        self._deferred_queue.append({
            'mark': mark_name,
            'path': img_path_str,
            'alt': alt_text,
        })

    def _process_deferred(self, idx: int, gen: int):
        """Nobatdaky suraty ýükleýär — her gezek diňe 1 surat."""
        self._deferred_after_id = None

        # Render nesli üýtgän bolsa (navigasiýa boldy) — duruzmak
        if gen != self._render_gen or idx >= len(self._deferred_queue):
            return

        info = self._deferred_queue[idx]
        tk_img = self._resolve_image(info['path'])

        if tk_img:
            self.text.config(state=tk.NORMAL)
            try:
                mark_pos = self.text.index(info['mark'])
                self._images.append(tk_img)
                self.text.image_create(mark_pos, image=tk_img)

                alt = info['alt']
                if alt and alt.lower() not in ('surat', 'image', 'img', ''):
                    self.text.insert(f"{mark_pos}+1c",
                                     f"{alt}\n", "image_caption")
            except tk.TclError:
                pass  # Mark ýok bolsa sessiz geç
            finally:
                self.text.config(state=tk.DISABLED)

        # Indiki suraty meýilleşdir
        next_idx = idx + 1
        if next_idx < len(self._deferred_queue) and gen == self._render_gen:
            self._deferred_after_id = self.after(
                _IMAGE_LOAD_DELAY_MS,
                lambda: self._process_deferred(next_idx, gen))

    # ══════════════════════════════════════════════════════════
    #  Surat çözme we ýükleme
    # ══════════════════════════════════════════════════════════
    def _resolve_image(self, img_path_str: str):
        """Surat ýoluny çözýär, keşden alýar ýa-da ýükleýär."""
        # Goldanmaýan formatlar
        if any(img_path_str.endswith(ext) for ext in _UNSUPPORTED_EXTS):
            return None

        img_path = self._resolve_image_path(img_path_str)
        if img_path is None or not img_path.exists():
            return None

        cache_key = str(img_path)
        if cache_key in self._image_cache:
            return self._image_cache[cache_key]

        try:
            img = Image.open(img_path)

            # Ölçeg sazlamasy
            w, h = img.width, img.height
            if w > _MAX_IMG_WIDTH:
                ratio = _MAX_IMG_WIDTH / w
                w, h = _MAX_IMG_WIDTH, int(h * ratio)
            if h > _MAX_IMG_HEIGHT:
                ratio = _MAX_IMG_HEIGHT / h
                w, h = int(w * ratio), _MAX_IMG_HEIGHT

            if (w, h) != (img.width, img.height):
                img = img.resize((w, h), Image.Resampling.LANCZOS)

            tk_img = ImageTk.PhotoImage(img)

            # Keş ölçegini çäkle (LRU stilinde: köne elementleri aýyr)
            if len(self._image_cache) >= _MAX_IMAGE_CACHE:
                oldest_key = next(iter(self._image_cache))
                del self._image_cache[oldest_key]

            self._image_cache[cache_key] = tk_img
            return tk_img
        except Exception:
            return None

    def _resolve_image_path(self, img_path_str: str) -> Path | None:
        """Surat faýlynyň doly ýoluny tapýar."""
        img_path = self._docs_dir / img_path_str
        if img_path.exists():
            return img_path

        # ../ru/images/ ýolunda gözle
        if '../ru/' in img_path_str:
            alt_str = img_path_str.replace('../ru/', '')
            ru_docs = self._docs_dir.parent / 'ru'
            alt_path = ru_docs / alt_str
            if alt_path.exists():
                return alt_path

        # Absolute resolve
        resolved = (self._docs_dir / img_path_str).resolve()
        if resolved.exists():
            return resolved

        return None

    # ══════════════════════════════════════════════════════════
    #  Kömekçi funksiyalar
    # ══════════════════════════════════════════════════════════
    # ══════════════════════════════════════════════════════════
    #  MILITARY-GRADE TABLE RENDERING SYSTEM
    # ══════════════════════════════════════════════════════════

    # ── Tablisa reňk palitasy ────────────────────────────────
    _TBL = {
        "header_bg":       "#1A2E0A",   # Garaňky harby ýaşyl header fon
        "header_fg":       "#A8D86E",   # Ýagty ýaşyl header tekst
        "header_border":   "#4E6630",   # Header aşaky çyzyk
        "accent_line":     "#5E7C3A",   # Ýokarky aksent çyzyk (glow)
        "row_even":        "#12141A",   # Jübüt setir — gaty garaňky
        "row_odd":         "#161A22",   # Täk setir — biraz açygrak
        "hover_bg":        "#1C2A14",   # Hover — ýumşak ýaşyl öwüşgin
        "separator":       "#1E2230",   # Setir arasy çyzyk
        "value_bright":    "#E8ECF0",   # Bahalar — ýagty ak
        "value_number":    "#7FBF40",   # Sanlar / möhüm bahalar — ýaşyl glow
        "label_fg":        "#8A919A",   # Parametr atlary — ýumşak çal
        "index_fg":        "#4E6630",   # Index belgisi — öçügsi ýaşyl
        "border_outer":    "#2A381A",   # Daşky çarçywa
    }

    def _flush_table(self, rows: list[list[str]]):
        """Military-grade Tkinter widget tablisa — harby dashboard stili."""
        if not rows:
            return

        self.text.insert(tk.END, "\n", "spacer")
        max_cols = max(len(r) for r in rows)

        # Tablisa giňligini hasapla — _MAX_CONTENT_WIDTH-den ASLA geçmeli däl
        try:
            tw = self.text.winfo_width()
            padx = int(self.text.cget("padx"))
        except Exception:
            tw = 900
            padx = _MIN_PADX
        available_w = tw - padx * 2 - 20
        table_w = min(available_w, _MAX_CONTENT_WIDTH - 40)
        if table_w < 300:
            table_w = 300

        # ── Daşky wrapper — tebigy ölçeg, çep tarapda ────────
        outer = tk.Frame(self.text, bg=self._TBL["border_outer"])

        # Ýokarky aksent çyzyk (1px ýaşyl glow)
        accent_bar = tk.Frame(outer, bg=self._TBL["accent_line"], height=1)
        accent_bar.pack(fill=tk.X, side=tk.TOP)

        # Tablisa frame
        table_frame = tk.Frame(outer, bg=self._TBL["separator"])

        if max_cols == 2:
            self._render_kv_table(table_frame, rows, table_w)
        else:
            self._render_grid_table(table_frame, rows, max_cols, table_w)

        table_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=(0, 1))

        # Mouse wheel scroll forwarding
        self._bind_scroll_recursive(outer)

        # Text widget-e embed et — çep tarapda (padx=0)
        self.text.window_create(tk.END, window=outer)
        self._images.append(outer)
        self.text.insert(tk.END, "\n", "spacer")

    def _bind_scroll_recursive(self, widget):
        """Ähli child widgetlere mouse wheel scroll-y forward edýär."""
        def _forward_scroll(event):
            self.text.yview_scroll(int(-1 * (event.delta / 120)), "units")
        widget.bind("<MouseWheel>", _forward_scroll)
        for child in widget.winfo_children():
            self._bind_scroll_recursive(child)

    # ── Setir hover effekti kömekçileri ──────────────────────
    @staticmethod
    def _make_row_hover_enter(labels, sep_labels, hover_bg):
        def handler(event):
            for lbl in labels:
                lbl.configure(bg=hover_bg)
            for sep in sep_labels:
                sep.configure(bg=hover_bg)
        return handler

    @staticmethod
    def _make_row_hover_leave(labels, sep_labels, original_bg, sep_bg):
        def handler(event):
            for lbl in labels:
                lbl.configure(bg=original_bg)
            for sep in sep_labels:
                sep.configure(bg=sep_bg)
        return handler

    def _is_numeric_value(self, text: str) -> bool:
        """Tekst san / ölçeg birligi öz içine alýarmy barlaýar."""
        patterns = [
            r'\d+',                      # islendik san
            r'[≤≥<>±]',                  # deňeşdirme nyşanlary
            r'\b(km|m|mm|cm|kg|g|t)\b',  # ölçeg birlikleri
            r'\b(MHz|GHz|kHz|Hz)\b',     # ýygylyk
            r'\b(W|kW|MW|V|kV|A)\b',     # elektrik
            r'\b(m/s|km/sag|km²)\b',     # tizlik / meýdan
            r'%',                         # göterim
            r'°[CF]?',                    # gradus
            r'\bm²\b',                   # meýdan
        ]
        for p in patterns:
            if re.search(p, text):
                return True
        return False

    def _render_kv_table(self, parent: tk.Frame, rows: list[list[str]], table_w: int = 780):
        """2 sütünli KEY:VALUE tablisa — military dashboard card stili."""
        T = self._TBL

        # Başlyk setirini kesgitle
        start_idx = 0
        header_text = None
        if rows:
            h0 = self._clean_cell(rows[0][0]).lower()
            generic_labels = ('parametr', 'параметр', 'parameter', 'görkeziji',
                              'показатель', 'наименование', 'ady', 'название',
                              't/b', '№', 'no', '')
            if h0 in generic_labels:
                start_idx = 1
                h0_disp = self._clean_cell(rows[0][0])
                h1_disp = self._clean_cell(rows[0][1]) if len(rows[0]) > 1 else ""
                if h0_disp or h1_disp:
                    header_text = (h0_disp, h1_disp)
            else:
                h1 = self._clean_cell(rows[0][1]) if len(rows[0]) > 1 else ""
                header_text = (self._clean_cell(rows[0][0]), h1)
                start_idx = 1

        # Sütün giňlikleri — weight bilen, tebigy ölçeg
        parent.columnconfigure(0, weight=0)
        parent.columnconfigure(1, weight=3)
        parent.columnconfigure(2, weight=2)

        grid_row = 0

        # ── Header setiri ────────────────────────────────────
        if header_text:
            hdr_bg = T["header_bg"]

            tk.Label(parent, text="№", font=("Segoe UI", 10, "bold"),
                     fg=T["header_fg"], bg=hdr_bg, anchor="center",
                     width=3, pady=6).grid(row=grid_row, column=0, sticky="nsew")

            tk.Label(parent, text=header_text[0], font=("Segoe UI", 12, "bold"),
                     fg=T["header_fg"], bg=hdr_bg, anchor="w",
                     padx=8, pady=6).grid(row=grid_row, column=1, sticky="nsew")

            tk.Label(parent, text=header_text[1], font=("Segoe UI", 12, "bold"),
                     fg=T["header_fg"], bg=hdr_bg, anchor="e",
                     padx=8, pady=6).grid(row=grid_row, column=2, sticky="nsew")

            grid_row += 1

            # Header aşaky bölüji
            for ci in range(3):
                tk.Frame(parent, bg=T["header_border"], height=1
                         ).grid(row=grid_row, column=ci, sticky="ew")
            grid_row += 1

        # ── Data setirler ────────────────────────────────────
        data_num = 0
        data_rows = []
        for idx in range(start_idx, len(rows)):
            row = rows[idx]
            label = self._clean_cell(row[0]) if len(row) > 0 else ""
            value = self._clean_cell(row[1]) if len(row) > 1 else ""
            if not label and not value:
                continue
            data_rows.append((label, value))

        for data_idx, (label, value) in enumerate(data_rows):
            row_bg = T["row_even"] if data_idx % 2 == 0 else T["row_odd"]
            data_num += 1

            val_fg = T["value_number"] if self._is_numeric_value(value) else T["value_bright"]

            # Index
            idx_lbl = tk.Label(parent, text=str(data_num), font=("Consolas", 10),
                               fg=T["index_fg"], bg=row_bg, anchor="center",
                               width=3, pady=5)
            idx_lbl.grid(row=grid_row, column=0, sticky="nsew")

            # Parametr ady
            name_lbl = tk.Label(parent, text=label, font=("Segoe UI", 12),
                                fg=T["label_fg"], bg=row_bg, anchor="w",
                                padx=8, pady=5)
            name_lbl.grid(row=grid_row, column=1, sticky="nsew")

            # Baha
            val_lbl = tk.Label(parent, text=value, font=("Segoe UI", 12, "bold"),
                               fg=val_fg, bg=row_bg, anchor="e",
                               padx=8, pady=5)
            val_lbl.grid(row=grid_row, column=2, sticky="nsew")

            # Hover effekti
            row_labels = [idx_lbl, name_lbl, val_lbl]

            # Separator — soňky setir bolmasa
            sep_widgets = []
            if data_idx < len(data_rows) - 1:
                grid_row += 1
                for ci in range(3):
                    sep = tk.Frame(parent, bg=T["separator"], height=1)
                    sep.grid(row=grid_row, column=ci, sticky="ew")
                    sep_widgets.append(sep)

            enter_h = self._make_row_hover_enter(row_labels, sep_widgets, T["hover_bg"])
            leave_h = self._make_row_hover_leave(row_labels, sep_widgets, row_bg, T["separator"])
            for w in row_labels:
                w.bind("<Enter>", enter_h)
                w.bind("<Leave>", leave_h)

            grid_row += 1

    def _render_grid_table(self, parent: tk.Frame, rows: list[list[str]], max_cols: int, table_w: int = 780):
        """3+ sütünli tablisa — military grid layout, zebra + hover + index."""
        T = self._TBL

        has_index = max_cols >= 2
        col_offset = 1 if has_index else 0
        total_cols = max_cols + col_offset

        # Sütün weight — tebigy ölçeg
        if has_index:
            parent.columnconfigure(0, weight=0)
        for ci in range(max_cols):
            w = 3 if ci == 0 else 2
            parent.columnconfigure(ci + col_offset, weight=w)

        grid_row = 0

        for idx, row in enumerate(rows):
            while len(row) < max_cols:
                row.append("")

            is_header = (idx == 0)

            if is_header:
                row_bg = T["header_bg"]

                if has_index:
                    tk.Label(parent, text="№", font=("Segoe UI", 10, "bold"),
                             fg=T["header_fg"], bg=row_bg, anchor="center",
                             width=3, pady=6).grid(row=grid_row, column=0, sticky="nsew")

                for ci, cell in enumerate(row):
                    text = self._clean_cell(cell) or "—"
                    anchor = "w" if ci == 0 else "center"
                    tk.Label(parent, text=text, font=("Segoe UI", 12, "bold"),
                             fg=T["header_fg"], bg=row_bg, anchor=anchor,
                             padx=6, pady=6).grid(row=grid_row, column=ci + col_offset, sticky="nsew")

                grid_row += 1
                for ci in range(total_cols):
                    tk.Frame(parent, bg=T["header_border"], height=1
                             ).grid(row=grid_row, column=ci, sticky="ew")
                grid_row += 1

            else:
                data_idx = idx - 1
                row_bg = T["row_even"] if data_idx % 2 == 0 else T["row_odd"]

                row_labels = []

                if has_index:
                    idx_lbl = tk.Label(parent, text=str(idx), font=("Consolas", 10),
                                       fg=T["index_fg"], bg=row_bg, anchor="center",
                                       width=3, pady=5)
                    idx_lbl.grid(row=grid_row, column=0, sticky="nsew")
                    row_labels.append(idx_lbl)

                for ci, cell in enumerate(row):
                    text = self._clean_cell(cell) or "—"

                    if ci == 0:
                        fg = T["label_fg"]
                        anchor = "w"
                        font = ("Segoe UI", 12)
                    else:
                        fg = T["value_number"] if self._is_numeric_value(text) else T["value_bright"]
                        anchor = "center"
                        font = ("Segoe UI", 12, "bold")

                    lbl = tk.Label(parent, text=text, font=font,
                                   fg=fg, bg=row_bg, anchor=anchor,
                                   padx=6, pady=5)
                    lbl.grid(row=grid_row, column=ci + col_offset, sticky="nsew")
                    row_labels.append(lbl)

                # Separator
                sep_widgets = []
                is_last = (idx == len(rows) - 1)
                if not is_last:
                    grid_row += 1
                    for ci in range(total_cols):
                        sep = tk.Frame(parent, bg=T["separator"], height=1)
                        sep.grid(row=grid_row, column=ci, sticky="ew")
                        sep_widgets.append(sep)

                enter_h = self._make_row_hover_enter(row_labels, sep_widgets, T["hover_bg"])
                leave_h = self._make_row_hover_leave(row_labels, sep_widgets, row_bg, T["separator"])
                for w in row_labels:
                    w.bind("<Enter>", enter_h)
                    w.bind("<Leave>", leave_h)

                grid_row += 1

    def _clean_cell(self, cell: str) -> str:
        """Tablisa öýjügini arassalaýar — bold markdown-y aýyrýar."""
        text = cell.strip()
        # **bold** aýyr
        text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
        # *italic* aýyr
        text = re.sub(r'\*([^*]+)\*', r'\1', text)
        # Artykmaç boşluklary bir probele öwür
        text = re.sub(r'  +', ' ', text)
        return text

    def _insert_formatted_text(self, text: str, default_tag: str = "body"):
        """Bold, italic we inline kod tegleri bilen tekst goýýar — has professional."""
        # Inline kod: `code`
        parts = re.split(r'(`[^`]+`)', text)
        for part in parts:
            if part.startswith('`') and part.endswith('`'):
                self.text.insert(tk.END, part[1:-1], "code_inline")
                continue

            # Bold we italic
            subparts = re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', part)
            for subpart in subparts:
                if subpart.startswith('**') and subpart.endswith('**'):
                    self.text.insert(tk.END, subpart[2:-2], "bold")
                elif subpart.startswith('*') and subpart.endswith('*'):
                    self.text.insert(tk.END, subpart[1:-1], "italic")
                else:
                    self.text.insert(tk.END, subpart, default_tag)

    def scroll_to_line(self, line_num: int):
        """Berlen setire geçýär."""
        self.text.config(state=tk.NORMAL)
        self.text.see(f"{line_num}.0")
        self.text.config(state=tk.DISABLED)

    def clear(self):
        """Ekrany arassalaýar we deferred ýüklemeleri ýatyrýar."""
        self._cancel_deferred()
        self.text.config(state=tk.NORMAL)
        self.text.delete("1.0", tk.END)
        self._images.clear()
        self.text.config(state=tk.DISABLED)

    # ══════════════════════════════════════════════════════════
    #  GÖZLEG we HIGHLIGHT funksiýalary
    # ══════════════════════════════════════════════════════════
    @staticmethod
    def _hl_variants(s: str) -> list[str]:
        """Sözüň kiçi-harp we türkmençe→latyn wariantlaryny gaýtarýar."""
        s = s.lower().strip()
        repl = {'ş': 's', 'ç': 'c', 'ý': 'y', 'ž': 'z',
                'ä': 'a', 'ö': 'o', 'ü': 'u', 'ň': 'n'}
        lat = s
        for a, b in repl.items():
            lat = lat.replace(a, b)
        return [s] if lat == s else [s, lat]

    def find_and_highlight(self, query: str, anchor: str | None = None):
        """Gözleg sözlerini tapýar, highlight edýär we tapylan ýere süýşýär.

        query  — sorag (köp sözli bolsa, HER söz aýratyn gözlenýär — şonuň üçin
                 takyk fraza tekstde bolmasa-da degişli sözler bellenýär).
        anchor — netijäniň başlygy/teksti; berlse şol bölüme ilki süýşýär.
        Türkmençe harp wariantlaryny (ş→s, ç→c …) hem goldaýar.
        """
        if not query or len(query) < 2:
            return

        self.clear_highlight()

        # Sorag sözlerine böl (>=2 harp), her biriniň wariantlary bilen
        words = [w for w in re.split(r'\s+', query.lower().strip())
                 if len(w) >= 2]
        if not words:
            words = [query.lower().strip()]
        terms: list[str] = []
        for w in words:
            terms.extend(self._hl_variants(w))
        terms = list(dict.fromkeys(terms))   # dublikatlary aýyr

        self.text.config(state=tk.NORMAL)
        match_count = 0
        try:
            for term in terms:
                start_pos = "1.0"
                while True:
                    pos = self.text.search(term, start_pos, stopindex=tk.END, nocase=1)
                    if not pos:
                        break
                    end_pos = f"{pos}+{len(term)}c"
                    self.text.tag_add("search_highlight", pos, end_pos)
                    match_count += 1
                    start_pos = end_pos
        finally:
            self.text.config(state=tk.DISABLED)

        # Süýşme nokady: ilki anchor (başlyk), bolmasa birinji bellenen söz
        target = None
        if anchor and len(anchor.strip()) >= 2:
            for av in self._hl_variants(anchor.strip()[:60]):
                p = self.text.search(av, "1.0", stopindex=tk.END, nocase=1)
                if p:
                    target = p
                    break
        if target is None:
            ranges = self.text.tag_ranges("search_highlight")
            if ranges:
                target = str(ranges[0])

        if target:
            try:
                line_num = int(target.split('.')[0])
                self.text.see(f"{max(1, line_num - 2)}.0")
            except Exception:
                pass
            self.text.see(target)

        try:
            print(f"[DEBUG] Highlight: '{query}' → {match_count} tapyldy (anchor={bool(anchor)})")
        except Exception:
            pass

    def clear_highlight(self):
        """Ähli highlight-lary aýyrýar."""
        self.text.config(state=tk.NORMAL)
        self.text.tag_remove("search_highlight", "1.0", tk.END)
        self.text.config(state=tk.DISABLED)
