"""
FK-2000 Bilim Merkezi — Baş sahypa (pywebview launcher)
=======================================================
Täze Executive (harby haki + brass) dizaýnly baş sahypa/launcher.
HTML/CSS/JS interfeýs Edge WebView2-de görkezilýär (doly Chromium).

Routing:
  • HTML modullar (fire_zone, radar_phased, dolandyrysh_sim, radar gözleg/analiz)
    → täze pywebview penjirede açylýar (in-app).
  • Beýleki bölümler (doc, synag, simulýator, panel, dashboard, about ...)
    → klassik Tkinter programma şol bölümde açylýar (aýratyn proses).
"""
import sys
import os
import re
import time
import base64
import mimetypes
import threading
import subprocess
from pathlib import Path

import webview
import markdown

from app.theme import NAV_SECTIONS, HTML_APPS, RADAR_FILES, DOC_FILES
from app.i18n import t
from app.quiz_engine import QuizEngine
from app.search_engine import SearchEngine

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = Path(__file__).resolve().parent / "web"


def _img_data_uri(path):
    """Suraty base64 data-URI hökmünde okaýar (WebView2 file:// üçin)."""
    p = Path(path)
    try:
        if p.exists():
            mime = mimetypes.guess_type(str(p))[0] or "image/png"
            return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
    except Exception:
        pass
    return ""


def _kind(section_id):
    """Bölümiň görnüşi: home / doc / quiz / results / about / html / app."""
    if section_id == "home":
        return "home"
    if section_id == "quiz":
        return "quiz"
    if section_id == "dashboard":
        return "results"
    if section_id == "about":
        return "about"
    if section_id in DOC_FILES:
        return "doc"
    if section_id in HTML_APPS or section_id in RADAR_FILES:
        return "html"
    return "app"


def _embed_imgs(html, base):
    """Markdown suratlaryny base64 data-URI hökmünde göni HTML-e siňdirýär
    (WebView2 file:// subresource-lary bloklaýandygy üçin)."""
    def repl(m):
        src = m.group(1)
        if src.startswith(("http://", "https://", "data:")):
            return m.group(0)
        p = (base / src).resolve()
        try:
            if p.exists() and p.stat().st_size < 12 * 1024 * 1024:
                mime = mimetypes.guess_type(str(p))[0] or "image/png"
                b64 = base64.b64encode(p.read_bytes()).decode("ascii")
                return f'src="data:{mime};base64,{b64}"'
        except Exception:
            pass
        return m.group(0)
    return re.sub(r'src="([^"]+)"', repl, html)

# Baş sahypadaky interaktiw modul kartlary (tertip boýunça)
CARD_IDS = ["radar_search", "fire_zone", "radar_phased", "dolandyrysh_sim",
            "simulator", "cabin_pano", "skk", "quiz"]

# Kart düşündirişleri (NAV_SECTIONS-da ýok — şu ýerde)
CARD_DESC = {
    "radar_search":    {"tm": "Nyşan gözlegi we klassifikasiýa", "ru": "Поиск и классификация целей",  "en": "Target detection & classification"},
    "fire_zone":       {"tm": "3D parametrik zona modeli",       "ru": "3D параметрическая модель зоны", "en": "3D parametric zone model"},
    "radar_phased":    {"tm": "Fazaly antenna görkezme",         "ru": "Фазированная антенна",          "en": "Phased-array visualization"},
    "dolandyrysh_sim": {"tm": "Operator söweş paneli",           "ru": "Боевая панель оператора",       "en": "Operator combat panel"},
    "simulator":       {"tm": "Söweş tälim režimi",              "ru": "Режим боевой тренировки",       "en": "Combat training mode"},
    "cabin_pano":      {"tm": "360° kabina görnüşi",             "ru": "Обзор кабины 360°",             "en": "360° cabin view"},
    "skk":             {"tm": "Söweş dolandyryş kompleksi",      "ru": "Комплекс боевого управления",   "en": "Battle control complex"},
    "quiz":            {"tm": "Bilim barlagy",                   "ru": "Проверка знаний",               "en": "Knowledge test"},
}

# Bölüm ady — TM/RU/EN. EN theme.py-da ýok, şonuň üçin TM-e gaýdýar.
def _labels(item):
    tm = item.get("label_tm", item.get("id", ""))
    ru = item.get("label_ru", tm)
    en = item.get("label_en", tm)
    return tm, ru, en


class Api:
    """JS-den çagyrylýan API (window.pywebview.api)."""

    def __init__(self):
        self.lang = "tm"
        self.window = None
        self._child_windows = []
        self._assets = None  # logo / hero suratlary (bir gezek okalýar)
        # Synag motory (klassik programma bilen şol bir netije faýly)
        self.quiz = QuizEngine(str(BASE_DIR / "quizzes"))
        self.quiz.load_questions(self.lang)
        self._quiz = []
        self._quiz_start = 0.0
        # Gözleg motory (iki dilli, doly offline) — indeksi arka planda gur
        self.search = SearchEngine(str(BASE_DIR / "docs" / "tm"))
        threading.Thread(target=self.search.build_index, daemon=True).start()

    # ── Dil ──────────────────────────────────────────────
    def set_lang(self, lang):
        self.lang = lang if lang in ("tm", "ru", "en") else "tm"
        # Synag soraglary diline görä — EN ýok bolsa, bar bolany ýüklenýär
        self.quiz.load_questions("tm" if self.lang == "en" else self.lang)
        return True

    # ── Bölümleri (nav + kartlar) ber ────────────────────
    def get_sections(self):
        nav = []
        for item in NAV_SECTIONS:
            if item.get("type") == "divider":
                nav.append({"div": 1})
                continue
            tm, ru, en = _labels(item)
            nav.append({"id": item["id"], "tm": tm, "ru": ru, "en": en,
                        "kind": _kind(item["id"])})

        nav_by_id = {it.get("id"): it for it in NAV_SECTIONS if "id" in it}
        cards = []
        for cid in CARD_IDS:
            it = nav_by_id.get(cid, {"id": cid})
            tm, ru, en = _labels(it)
            d = CARD_DESC.get(cid, {"tm": "", "ru": "", "en": ""})
            cards.append({
                "id": cid, "kind": _kind(cid),
                "tm": [tm, d["tm"]],
                "ru": [ru, d["ru"]],
                "en": [en, d["en"]],
            })

        self._ensure_assets()
        return {"nav": nav, "cards": cards,
                "logo": self._assets["logo"], "heroImg": self._assets["heroImg"]}

    def _ensure_assets(self):
        if self._assets is None:
            self._assets = {
                "logo": _img_data_uri(BASE_DIR / "main logo.png"),
                "heroImg": _img_data_uri(BASE_DIR / "dashboard.png"),
            }

    def _sec_name(self, sid):
        for it in NAV_SECTIONS:
            if it.get("id") == sid:
                tm, ru, en = _labels(it)
                return {"tm": tm, "ru": ru, "en": en}.get(self.lang, tm)
        return sid or "—"

    # ── Programma barada ─────────────────────────────────
    def get_about(self):
        if self.lang == "en":
            d = {
                "app_description": "A digital knowledge center for the FK-2000 system: organized storage and fast retrieval of all key information, and improved personnel readiness through interactive tests.",
                "dev_name": "Eziz Ysmailow",
                "dev_role": "Lieutenant",
                "dev_dept": "Department of Automated Control Systems",
                "dev_spec": "Information Security",
            }
        else:
            d = {k: t(k, self.lang) for k in
                 ("app_description", "dev_name", "dev_role", "dev_dept", "dev_spec")}
        self._ensure_assets()
        d["logo"] = self._assets["logo"]
        d["version"] = "1.0.0"
        return d

    # ── Synag ────────────────────────────────────────────
    def start_quiz(self, count):
        qs = self.quiz.generate_test(int(count))
        self._quiz = qs
        self._quiz_start = time.time()
        out = [{"question": q.get("question", ""),
                "options": q.get("_shuffled_options", [])} for q in qs]
        return {"questions": out, "total": len(out)}

    def submit_quiz(self, answers):
        if not self._quiz:
            return {"error": True}
        elapsed = time.time() - (self._quiz_start or time.time())
        answers = [int(a) for a in answers]
        result = self.quiz.calculate_results(self._quiz, answers, elapsed)
        score = result["score"]
        motiv_key = ("motiv_high" if score >= 80
                     else "motiv_mid" if score >= 50 else "motiv_low")
        lang_t = "ru" if self.lang == "ru" else "tm"
        result["motiv"] = t(motiv_key, lang_t)
        weak = []
        for dt in result.get("details", []):
            if not dt["is_correct"]:
                nm = self._sec_name(dt.get("section", ""))
                if nm not in weak:
                    weak.append(nm)
        result["weak"] = weak
        self._quiz = []
        return result

    # ── Netijeler (dashboard) ────────────────────────────
    def get_dashboard(self):
        stats = self.quiz.get_stats()
        recent = []
        for r in stats.get("recent", []):
            recent.append({
                "date": r.get("date", "—"),
                "section": self._sec_name(r.get("section", "")),
                "total": r.get("total", 0),
                "correct": r.get("correct", 0),
                "score": r.get("score", 0),
                "time": int(r.get("time_seconds", 0)),
            })
        return {"total_tests": stats["total_tests"],
                "avg_score": stats["avg_score"],
                "best_score": stats["best_score"], "recent": recent}

    # ── Kitap (markdown) mazmunyny HTML görnüşinde ber ────
    def get_doc(self, section_id):
        # section_id DOC_FILES açary (mysal "rlsn") ÝA faýl ady (mysal "05_rlsn")
        # bolup biler — ikisini-de goldaýarys.
        fname = DOC_FILES.get(section_id) or section_id
        # Faýl adyndan dogry nav açary tapyp, sözbaşyny düzgünleşdir
        stem2key = {v: k for k, v in DOC_FILES.items()}
        nav_id = section_id if section_id in DOC_FILES else stem2key.get(section_id, section_id)
        title = self._title(nav_id).replace("FK-2000 — ", "")

        # Saýlanan dilde, ýogsa beýleki dilde synanyş
        for lg in (self.lang, "tm", "ru"):
            md_path = BASE_DIR / "docs" / lg / f"{fname}.md"
            if md_path.exists():
                break
        else:
            return {"title": title,
                    "html": f"<p style='color:#c98'>Maglumat tapylmady: {fname}.md</p>"}

        text = md_path.read_text(encoding="utf-8")
        # Ilkinji H1-i sözbaşy hökmünde al (we mazmundan aýyr — header-de görkezilýär)
        html = markdown.markdown(
            text, extensions=["tables", "fenced_code", "sane_lists"])
        html = _embed_imgs(html, md_path.parent)
        return {"title": title, "html": html}

    # ── Gözleg (lokal, iki dilli) ────────────────────────
    def search_docs(self, query):
        q = (query or "").strip()
        if len(q) < 2:
            return {"answer": [], "results": []}
        qlang = self.search.detect_lang(q)
        answer = self.search.local_answer(q, max_lines=3, lang=qlang)
        results = self.search.search(q, max_results=24, lang=qlang)
        stem2key = {v: k for k, v in DOC_FILES.items()}
        for item in list(results) + list(answer):
            stem = item.get("section_id", "")
            item["doc_id"] = stem if stem in DOC_FILES else stem2key.get(stem, stem)
            item["section"] = self._sec_name(item["doc_id"])
        return {"answer": answer, "results": results, "qlang": qlang}

    # ── Navigasiýa (kart / menýu basylanda) ──────────────
    def navigate(self, section_id):
        try:
            if section_id == "home":
                return True
            if section_id in HTML_APPS or section_id in RADAR_FILES:
                self._open_html(section_id)
            else:
                self._open_tk(section_id)
        except Exception as e:
            print(f"[webview] navigate('{section_id}') error: {e}")
        return True

    # ── HTML moduly täze webview penjirede aç ────────────
    def _open_html(self, section_id):
        if section_id in HTML_APPS:
            filepath = BASE_DIR / HTML_APPS[section_id]
        else:
            # Radar modul faýllary FARR/data-da (radargame-da däl); ikisinem barla
            fname = RADAR_FILES[section_id]
            candidates = [BASE_DIR / "FARR" / "data" / fname,
                          BASE_DIR / "radargame" / fname]
            if getattr(sys, "frozen", False):
                candidates.insert(0, Path(sys._MEIPASS) / "FARR" / "data" / fname)
                candidates.insert(1, Path(sys._MEIPASS) / "radargame" / fname)
            filepath = next((c for c in candidates if c.exists()), candidates[0])

        title = self._title(section_id)
        if not filepath.exists():
            print(f"[webview] HTML tapylmady: {filepath}")
            return
        uri = filepath.as_uri()
        try:
            # In-app: täze webview penjire (file:// URI bilen)
            win = webview.create_window(title, uri,
                                        width=1280, height=860, min_size=(900, 600))
            self._child_windows.append(win)
        except Exception as e:
            # Ätiýaçlyk: brauzerde aç
            print(f"[webview] create_window failed ({e}); brauzerde açylýar")
            import webbrowser
            webbrowser.open(uri)

    # ── Tkinter bölümini aýratyn proses bilen aç ─────────
    def _open_tk(self, section_id):
        if getattr(sys, "frozen", False):
            cmd = [sys.executable, "--section", section_id]
        else:
            cmd = [sys.executable, str(BASE_DIR / "main.py"), "--section", section_id]
        subprocess.Popen(cmd, cwd=str(BASE_DIR))

    def _title(self, section_id):
        for it in NAV_SECTIONS:
            if it.get("id") == section_id:
                tm, ru, en = _labels(it)
                name = {"tm": tm, "ru": ru, "en": en}.get(self.lang, tm)
                return f"FK-2000 — {name}"
        return "FK-2000"


def launch():
    """Baş sahypa (launcher) penjiresini açýar."""
    api = Api()
    index = WEB_DIR / "home.html"
    window = webview.create_window(
        "FK-2000 Bilim Merkezi",
        str(index),
        js_api=api,
        width=1380, height=880,
        min_size=(1100, 700),
    )
    api.window = window
    # Windows-da Edge WebView2 (Chromium) — ähli effektler işleýär
    webview.start()
