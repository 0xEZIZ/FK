"""
FK-2000 Bilim Merkezi — PPTX/PPT Extraction Pipeline
=====================================================
Prezentasiýa faýllaryndan tekst we suratlary çykaryp,
gurluşly Markdown faýllaryny döredýär.

Pipeline: PPTX/PPT → Python → Text + Images → Markdown
"""

import os
import re
import sys
import time
import traceback
from pathlib import Path

# ── PPTX support ─────────────────────────────────────────────
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

# ── PPT → PPTX conversion (Windows COM) ─────────────────────
HAS_WIN32COM = False
try:
    import win32com.client
    HAS_WIN32COM = True
except ImportError:
    pass

# ── DOC support ──────────────────────────────────────────────
HAS_DOCX = False
try:
    import docx
    HAS_DOCX = True
except ImportError:
    pass

from PIL import Image
import io


# ═══════════════════════════════════════════════════════════════
#  Extraction Engine
# ═══════════════════════════════════════════════════════════════

class ExtractionEngine:
    """Prezentasiýa faýllaryndan maglumat çykaryjy."""

    def __init__(self, source_dir: str, output_dir: str):
        self.source_dir = Path(source_dir)
        self.output_dir = Path(output_dir)
        self.images_dir = self.output_dir / "images"
        self.images_dir.mkdir(parents=True, exist_ok=True)
        self.log_lines = []

    def log(self, msg: str):
        print(msg)
        self.log_lines.append(msg)

    # ── PPT → PPTX conversion ────────────────────────────────
    def convert_ppt_to_pptx(self, ppt_path: Path) -> Path | None:
        """Köne .ppt faýly PowerPoint COM arkaly .pptx-e öwürýär."""
        if not HAS_WIN32COM:
            self.log(f"  ⚠ pywin32 gurnalyp bilmedi, .ppt öwrülip bilinmedi: {ppt_path.name}")
            return None

        pptx_path = ppt_path.with_suffix('.converted.pptx')
        powerpoint = None
        try:
            self.log(f"  🔄 PPT → PPTX öwürýär: {ppt_path.name}")
            powerpoint = win32com.client.Dispatch("PowerPoint.Application")
            powerpoint.Visible = True
            powerpoint.WindowState = 2  # ppWindowMinimized
            powerpoint.DisplayAlerts = False

            presentation = powerpoint.Presentations.Open(
                str(ppt_path.resolve()), ReadOnly=True, Untitled=False, WithWindow=False
            )
            # 24 = ppSaveAsOpenXMLPresentation (.pptx)
            presentation.SaveAs(str(pptx_path.resolve()), 24)
            presentation.Close()
            self.log(f"  ✅ Öwrüldi: {pptx_path.name}")
            return pptx_path
        except Exception as e:
            self.log(f"  ❌ PPT öwürmek şowsuz: {e}")
            return None
        finally:
            if powerpoint:
                try:
                    powerpoint.Quit()
                except Exception:
                    pass

    # ── PPTX extraction ──────────────────────────────────────
    def extract_pptx(self, pptx_path: Path, output_name: str) -> Path | None:
        """PPTX faýldan tekst we suratlary çykaryp, Markdown döredýär."""
        try:
            prs = Presentation(str(pptx_path))
        except Exception as e:
            self.log(f"  ❌ PPTX açylyp bilmedi: {e}")
            return None

        md_lines = []
        img_counter = 0
        total_slides = len(prs.slides)

        for slide_idx, slide in enumerate(prs.slides, 1):
            slide_title = ""
            slide_texts = []
            slide_images = []

            for shape in slide.shapes:
                # ── Tekst çykarmak ─────────────────────────
                if shape.has_text_frame:
                    if hasattr(slide, 'shapes') and hasattr(slide.shapes, 'title') and shape == slide.shapes.title:
                        slide_title = shape.text.strip()
                    else:
                        for para in shape.text_frame.paragraphs:
                            text = para.text.strip()
                            if text:
                                level = para.level if para.level else 0
                                if level > 0:
                                    slide_texts.append(f"{'  ' * level}- {text}")
                                else:
                                    slide_texts.append(text)

                # ── Surat çykarmak ─────────────────────────
                if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    try:
                        img_counter += 1
                        image = shape.image
                        img_bytes = image.blob
                        img_ext = image.content_type.split('/')[-1]
                        if img_ext == 'jpeg':
                            img_ext = 'jpg'

                        img_filename = f"{output_name}_{img_counter:03d}.{img_ext}"
                        img_path = self.images_dir / img_filename

                        with open(img_path, 'wb') as f:
                            f.write(img_bytes)

                        # Suraty kiçeltmek (eger uly bolsa)
                        try:
                            img = Image.open(img_path)
                            if img.width > 1200:
                                ratio = 1200 / img.width
                                new_size = (1200, int(img.height * ratio))
                                img = img.resize(new_size, Image.LANCZOS)
                                img.save(img_path, quality=85)
                        except Exception:
                            pass

                        slide_images.append(f"![{slide_title or 'Surat'}](images/{img_filename})")
                    except Exception as e:
                        self.log(f"  ⚠ Surat çykarylyp bilmedi (slaýd {slide_idx}): {e}")

                # ── Tablisa çykarmak ───────────────────────
                if shape.has_table:
                    try:
                        table = shape.table
                        rows = []
                        for row in table.rows:
                            cells = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
                            rows.append(cells)

                        if rows:
                            col_count = len(rows[0])
                            slide_texts.append("")
                            slide_texts.append("| " + " | ".join(rows[0]) + " |")
                            slide_texts.append("| " + " | ".join(["---"] * col_count) + " |")
                            for row in rows[1:]:
                                # Sütün sanyny deňleşdir
                                while len(row) < col_count:
                                    row.append("")
                                slide_texts.append("| " + " | ".join(row[:col_count]) + " |")
                            slide_texts.append("")
                    except Exception as e:
                        self.log(f"  ⚠ Tablisa çykarylyp bilmedi (slaýd {slide_idx}): {e}")

                # ── Topar-şekillerdäki suratlar ────────────
                if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
                    try:
                        for child in shape.shapes:
                            if child.shape_type == MSO_SHAPE_TYPE.PICTURE:
                                img_counter += 1
                                image = child.image
                                img_bytes = image.blob
                                img_ext = image.content_type.split('/')[-1]
                                if img_ext == 'jpeg':
                                    img_ext = 'jpg'
                                img_filename = f"{output_name}_{img_counter:03d}.{img_ext}"
                                img_path = self.images_dir / img_filename
                                with open(img_path, 'wb') as f:
                                    f.write(img_bytes)
                                slide_images.append(f"![{slide_title or 'Surat'}](images/{img_filename})")
                    except Exception:
                        pass

            # ── Slaýdy Markdown-a ýazmak ──────────────────
            if slide_title:
                md_lines.append(f"\n## {slide_title}\n")

            for text in slide_texts:
                md_lines.append(text)

            for img in slide_images:
                md_lines.append(f"\n{img}\n")

            if slide_idx < total_slides:
                md_lines.append("\n---\n")

        # ── Markdown faýly ýazmak ─────────────────────────
        if not md_lines:
            self.log(f"  ⚠ Boş netije: {pptx_path.name}")
            return None

        md_path = self.output_dir / f"{output_name}.md"
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(md_lines))

        self.log(f"  ✅ {total_slides} slaýd, {img_counter} surat → {md_path.name}")
        return md_path

    # ── DOC extraction ────────────────────────────────────────
    def extract_doc(self, doc_path: Path, output_name: str) -> Path | None:
        """DOC/DOCX faýldan tekst çykarmak."""
        if not HAS_DOCX:
            self.log(f"  ⚠ python-docx gurnalyp bilmedi: {doc_path.name}")
            return None

        try:
            doc = docx.Document(str(doc_path))
        except Exception:
            # Köne .doc format — COM arkaly synanyşmak
            if HAS_WIN32COM:
                return self._extract_doc_via_com(doc_path, output_name)
            self.log(f"  ❌ DOC açylyp bilmedi: {doc_path.name}")
            return None

        md_lines = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            style = para.style.name.lower() if para.style else ""
            if "heading 1" in style:
                md_lines.append(f"\n# {text}\n")
            elif "heading 2" in style:
                md_lines.append(f"\n## {text}\n")
            elif "heading 3" in style:
                md_lines.append(f"\n### {text}\n")
            else:
                md_lines.append(text)

        md_path = self.output_dir / f"{output_name}.md"
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(md_lines))
        self.log(f"  ✅ DOC → {md_path.name}")
        return md_path

    def _extract_doc_via_com(self, doc_path: Path, output_name: str) -> Path | None:
        """Köne .doc faýly Word COM arkaly okamak."""
        word = None
        try:
            word = win32com.client.Dispatch("Word.Application")
            word.Visible = False
            doc = word.Documents.Open(str(doc_path.resolve()), ReadOnly=True)
            text = doc.Content.Text
            doc.Close(False)

            md_lines = text.split('\r')
            md_path = self.output_dir / f"{output_name}.md"
            with open(md_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(line.strip() for line in md_lines if line.strip()))
            self.log(f"  ✅ DOC (COM) → {md_path.name}")
            return md_path
        except Exception as e:
            self.log(f"  ❌ DOC COM şowsuz: {e}")
            return None
        finally:
            if word:
                try:
                    word.Quit()
                except Exception:
                    pass

    # ── MAIN PIPELINE ─────────────────────────────────────────
    def process_all(self) -> list[dict]:
        """Ähli faýllary işleýär."""
        results = []

        # Faýl → bölüm ady gatnaşygy
        FILE_MAP = {
            "FK-2000 prezentasiýa (2)++-.pptx":              "01_umumy",
            "ПРЕЗЕНТАЦИЯ ЗРК FK-2000.ppt":                    "01b_zrk_prezentasiya",
            "ТЕХНИЧЕСКОЕ ПРЕДЛОЖЕНИЕ ЗРК FK-2000.doc":        "01c_tehniki_teklip",
            "БОЕВАЯ_МАШИНА.pptx":                             "02_sowes_mashyny",
            "ЗРПК_.pptx":                                    "02b_zrpk",
            "ПУШКА.ppt":                                      "03_top_ulgamy",
            "РАКЕТА_В_ТПК.pptx":                              "04_raketa",
            "РЛСН.ppt":                                       "05_rlsn",
            "РЛСО.ppt":                                       "06_rlso",
            "LD-2 RLS.pptx":                                  "07_ld2",
            "СИСТЕМА_БОЕВОГО_УПРАВЛЕНИЯ_.pptx":               "08_dolandyrys",
            "ОБОРУДОВАНИЕ_СВЯЗИ_БМ.pptx":                    "09_aragatnasyk",
            "СИСТЕМА_РАСПРЕДЕЛЕНИЯ_И_ЭЛЕКТРОПИТАНИЯ.pptx":    "10_elektrik",
            "УЧЕБНОЕ_ПОСОБИЕ_СИСТЕМЫ_ОЭО.ppt":               "11_oeo",
            "МПР_И_ПА.ppt":                                  "12_mpr",
            "МЮМ_И_ЗИП.pptx":                                "13_zyp",
            "ТЗМ.ppt":                                       "14_tzm",
            "УПС.pptx":                                       "15_ups",
            "ШАССИ.ppt":                                      "16_shassi",
        }

        for filename, output_name in FILE_MAP.items():
            filepath = self.source_dir / filename
            if not filepath.exists():
                self.log(f"⚠ Faýl tapylmady: {filename}")
                continue

            self.log(f"\n{'═'*60}")
            self.log(f"📄 {filename}")
            self.log(f"{'═'*60}")

            suffix = filepath.suffix.lower()
            md_path = None

            if suffix == '.pptx':
                md_path = self.extract_pptx(filepath, output_name)

            elif suffix == '.ppt':
                # Ilki PPTX-e öwürmeli
                converted = self.convert_ppt_to_pptx(filepath)
                if converted:
                    md_path = self.extract_pptx(converted, output_name)
                    # Öwrülen faýly pozmak
                    try:
                        converted.unlink()
                    except Exception:
                        pass

            elif suffix in ('.doc', '.docx'):
                md_path = self.extract_doc(filepath, output_name)

            results.append({
                "file": filename,
                "output": output_name,
                "md_path": str(md_path) if md_path else None,
                "status": "OK" if md_path else "FAILED",
            })

        return results


# ═══════════════════════════════════════════════════════════════
#  CLI Entry Point
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Ýollar repo köküne görä (bu skript tools/ içinde)
    root_dir = Path(__file__).resolve().parent.parent
    source_dir = root_dir / "_source" / "documents"   # çeşme pptx/docx faýllar
    output_dir = root_dir / "docs" / "ru"

    print("=" * 60)
    print("  FK-2000 Bilim Merkezi — Extraction Pipeline")
    print("=" * 60)
    print(f"  Source: {source_dir}")
    print(f"  Output: {output_dir}")
    print("=" * 60)

    engine = ExtractionEngine(str(source_dir), str(output_dir))
    results = engine.process_all()

    print("\n" + "=" * 60)
    print("  NETIJE")
    print("=" * 60)
    ok = sum(1 for r in results if r["status"] == "OK")
    fail = sum(1 for r in results if r["status"] == "FAILED")
    print(f"  ✅ Üstünlikli: {ok}")
    print(f"  ❌ Şowsuz:     {fail}")

    # Log ýazmak
    log_path = root_dir / "logs" / "extraction_log.txt"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(engine.log_lines))
    print(f"\n  📋 Log: {log_path}")
