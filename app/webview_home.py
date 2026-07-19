"""
FK-2000 Bilim Merkezi — Baş sahypa (pywebview launcher)
=======================================================
Täze Executive (harby haki + brass) dizaýnly baş sahypa/launcher.
HTML/CSS/JS interfeýs Edge WebView2-de görkezilýär (doly Chromium).

Routing:
  • HTML modullar (fire_zone, radar_phased, dolandyrysh_sim, radar gözleg/analiz,
    öňki Tkinter panellary — boevoy/upravleniye) → täze pywebview penjirede açylýar.
  • Doc / synag / dashboard / about → göni şu baş penjiräniň içinde (HTML) görkezilýär.
"""
import sys
import os
import re
import json
import time
import base64
import functools
import mimetypes
import threading
import http.server
import urllib.parse
from pathlib import Path

import webview
import markdown

from app.applog import log
from app.theme import NAV_SECTIONS, HTML_APPS, RADAR_FILES, DOC_FILES
from app.i18n import t
from app.quiz_engine import QuizEngine
from app.search_engine import SearchEngine

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = Path(__file__).resolve().parent / "web"


# Chromium baýdaklary — köne/gowşak maşynlarda 3D-niň doňmagynyň öňüni alýar.
#
# Sebäp: Chromium köne wideo-sürüjileri "gara sanawa" salýar we WebGL-i GPU-syz,
# programma arkaly (SwiftShader) render edýär. Three.js sahnasy doly ekranda
# şonda düýbünden doňýar. --ignore-gpu-blocklist Intel HD ýaly integrirlenen
# GPU-ny mejbury işletdirýär.
#
# Bu baýdaklar WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS daşky üýtgeýjisi arkaly
# berilýär — WebView2 ony pywebview-iň öz baýdaklarynyň ÜSTÜNE goşýar
# (barlanyldy: --remote-debugging-port env arkaly işleýär).
_GPU_FLAGS = (
    "--ignore-gpu-blocklist",           # köne sürüjide-de GPU ulan (esasy düzediş)
    "--enable-gpu-rasterization",       # rasterizasiýany GPU-a geçir
    "--enable-zero-copy",               # GPU-a artykmaç göçürmesiz ber
    "--disable-background-timer-throttling",   # arka planda sim haýallamasyn
    "--disable-renderer-backgrounding",
)


def configure_webview2_gpu():
    """WebView2 açylmazdan ÖŇ çagyrylmaly — Runtime env-i şonda okaýar."""
    key = "WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"
    existing = os.environ.get(key, "").strip()
    flags = " ".join(_GPU_FLAGS)
    os.environ[key] = f"{existing} {flags}".strip() if existing else flags


def _app_dir():
    """Programma faýllarynyň duran papkasy (.exe ýanynda ýa dev-de BASE_DIR)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return BASE_DIR


def bundled_webview2_runtime():
    """Portable: .exe ýanynda bukulan WebView2 (Chromium) motory barmy?

    Näbelli ministrlik PC-de WebView2 gurnalmadyk bolup biler. Şol ýagdaýda-da
    premium baş sahypa doňman açylsyn diýip, motory portable papka bukýarys.
    Papkany tapsak, ýoluny gaýtarýarys (WEBVIEW2_BROWSER_EXECUTABLE_FOLDER üçin).
    """
    base = _app_dir()
    for cand in (base / "WebView2Runtime",
                 base / "_internal" / "WebView2Runtime"):
        if (cand / "msedgewebview2.exe").is_file():
            return cand
    return None


def configure_webview2_runtime():
    """Bukulan runtime bar bolsa, WebView2-ä şony ulanmagy tabşyrýar (fixed
    version rejimi). webview.start()-dan ÖŇ, GPU baýdaklaryndan öň bolmaly."""
    rt = bundled_webview2_runtime()
    if rt is not None:
        os.environ["WEBVIEW2_BROWSER_EXECUTABLE_FOLDER"] = str(rt)
        log(f"[webview] bukulan WebView2 motory ulanylýar: {rt}")
        return True
    return False


def webview2_available():
    """WebView2 Runtime (Chromium) barmy?

    pywebview WebView2 tapmasa DUÝDURYŞSYZ köne IE11 (MSHTML) motoryna geçýär
    (winforms.py: `is_chromium = ... and _is_chromium() ...`) — `gui='edgechromium'`
    berseň-de bu barlagy aýlanyp geçip bolmaýar. IE11 baş sahypany, Three.js
    simulýatorlaryny we ES-module faýllary açyp bilmeýär: ekran doňýar.
    Şonuň üçin motory ÖZÜMIZ öňünden barlaýarys.
    """
    if sys.platform != "win32":
        return False
    # Portable: .exe ýanynda öz motorymyz bukulan bolsa, ulgamdaky WebView2-e
    # asla garaşly däl — reýestr barlagyny sowup geçýäris (fixed version rejimi).
    if os.environ.get("WEBVIEW2_BROWSER_EXECUTABLE_FOLDER") or bundled_webview2_runtime():
        return True
    import winreg

    # WebView2 .NET Framework 4.6.2+ talap edýär
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full") as k:
            if winreg.QueryValueEx(k, "Release")[0] < 394802:
                return False
    except OSError:
        return False

    # Evergreen Runtime-yň klient GUID-i; HKLM (ähli ulanyjy) ýa HKCU (bir ulanyjy)
    guid = "{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
    for root, path in (
        (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{guid}"),
        (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\Microsoft\EdgeUpdate\Clients\{guid}"),
        (winreg.HKEY_CURRENT_USER, rf"SOFTWARE\Microsoft\EdgeUpdate\Clients\{guid}"),
    ):
        try:
            with winreg.OpenKey(root, path) as k:
                pv = winreg.QueryValueEx(k, "pv")[0]
                if pv and pv != "0.0.0.0":
                    return True
        except OSError:
            continue
    return False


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
    return "app"  # ätiýaç — häzir hiç bir bölüm bu görnüşde galmaýar


def _embed_imgs(html, base):
    """Markdown suratlaryny base64 data-URI hökmünde göni HTML-e siňdirýär
    (WebView2 file:// subresource-lary bloklaýandygy üçin).

    Faýl tapylmasa <img> düýbünden aýrylýar — ýogsam WebView2 döwük surat
    ikonkasyny we alt tekstini görkezýär."""
    def find(src):
        for cand in (src, urllib.parse.unquote(src)):
            p = (base / cand).resolve()
            try:
                if p.is_file() and p.stat().st_size < 12 * 1024 * 1024:
                    return p
            except OSError:
                pass
        return None

    def repl(m):
        tag, src = m.group(0), m.group(1)
        if src.startswith(("http://", "https://", "data:")):
            return tag
        p = find(src)
        if p is None:
            return ""
        try:
            mime = mimetypes.guess_type(str(p))[0] or "image/png"
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        except OSError:
            return ""
        return tag.replace(f'src="{src}"', f'src="data:{mime};base64,{b64}"')

    html = re.sub(r'<img\b[^>]*?\bsrc="([^"]*)"[^>]*>', repl, html)
    return re.sub(r'<p>\s*</p>', "", html)   # surat aýrylan boş abzaslar

# Baş sahypadaky interaktiw modul kartlary (tertip boýunça)
CARD_IDS = ["fire_zone", "radar_phased",
            "sim3d", "cabin_pano",
            "electro", "dolandyrysh_sim", "rlsn_display", "oeo_display",
            "tumbler_upr", "tumbler_rlsn", "tumbler_oeo", "quiz"]

# Kart düşündirişleri (NAV_SECTIONS-da ýok — şu ýerde)
CARD_DESC = {
    "fire_zone":       {"tm": "3D parametrik zona modeli",       "ru": "3D параметрическая модель зоны", "en": "3D parametric zone model"},
    "radar_phased":    {"tm": "Fazaly antenna görkezme",         "ru": "Фазированная антенна",          "en": "Phased-array visualization"},
    "sim3d":           {"tm": "Raketa–dron söweşi, kabina, displeýler — hemmesi bir ýerde", "ru": "Бой ракета–дрон, кабина, дисплеи — всё в одном", "en": "Missile–drone combat, cabin, displays — all in one"},
    "electro":         {"tm": "Elektrik üpjünçilik ekrany (KDU)","ru": "Экран электроснабжения (КДУ)",  "en": "Power supply screen"},
    "dolandyrysh_sim": {"tm": "Söweş dolandyryş АРМ paneli",     "ru": "АРМ боевого управления",        "en": "Combat control panel"},
    "rlsn_display":    {"tm": "Nyşan beriji RLS ekrany",         "ru": "Экран наведения РЛСН",          "en": "RLSN targeting display"},
    "oeo_display":     {"tm": "Optiko-elektron displeý",         "ru": "Оптико-электронный дисплей",    "en": "Electro-optical display"},
    "tumbler_upr":     {"tm": "Dolandyryş tumbler paneli",       "ru": "Панель тумблеров управления",   "en": "Control toggle panel"},
    "tumbler_rlsn":    {"tm": "RLSN tumbler paneli",             "ru": "Панель тумблеров РЛСН",         "en": "RLSN toggle panel"},
    "tumbler_oeo":     {"tm": "OEO tumbler paneli",              "ru": "Панель тумблеров ОЭО",          "en": "EO toggle panel"},
    "cabin_pano":      {"tm": "Kabina içi — displeýe bas, gir",  "ru": "Внутри кабины — войди в дисплей", "en": "Inside the cabin — enter a display"},
    "quiz":            {"tm": "Bilim barlagy",                   "ru": "Проверка знаний",               "en": "Knowledge test"},
}

# Bölüm ady — TM/RU/EN. EN theme.py-da ýok, şonuň üçin TM-e gaýdýar.
def _labels(item):
    tm = item.get("label_tm", item.get("id", ""))
    ru = item.get("label_ru", tm)
    en = item.get("label_en", tm)
    return tm, ru, en


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Log çykarmaýan statiki faýl handler-i."""
    def log_message(self, *a, **k):
        pass

    def end_headers(self):
        # WebView2 keşlemesin — rebuild edilen modullar/modeller hemişe täze ýüklensin
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


def _start_static_server(root):
    """BASE_DIR-i hyzmat edýän ýerli HTTP serweri (ES-module modullar üçin).
    file:// Chromium-da modul import-laryny CORS bilen bloklaýar — http çözýär."""
    try:
        handler = functools.partial(_QuietHandler, directory=str(root))
        httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        port = httpd.server_address[1]
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        print(f"[webview] statiki serwer: http://127.0.0.1:{port}")
        return port
    except Exception as e:
        print(f"[webview] statiki serwer açylmady: {e}")
        return None


def _back_button_js(lang):
    """Modul sahypasynda: Esc → pywebview.api.close() (baş ekrana gaýt).
    Hemişe görünýän düwme ýok — diňe açylanda gysga maslahat çykýar we 3 sek-de ýitýär."""
    hint = {"tm": "Esc — yza dolan", "ru": "Esc — назад", "en": "Esc — back"}.get(lang, "Esc — yza dolan")
    lbl = json.dumps(hint)
    return """
    (function(){
      if(window.__fk_esc_bound) return; window.__fk_esc_bound=true;
      document.addEventListener('keydown',function(e){
        if(e.key==='Escape'){ try{ window.pywebview.api.close(); }catch(_){} }
      });
      var h=document.createElement('div');
      h.id='__fk_hint'; h.textContent=%LBL%;
      h.style.cssText='position:fixed;top:16px;left:16px;z-index:2147483647;'+
        'font:600 13px Roboto,\\'Segoe UI\\',sans-serif;letter-spacing:.5px;color:#ecd089;'+
        'background:rgba(8,11,6,.82);border:1px solid rgba(204,169,79,.5);'+
        'border-radius:10px;padding:8px 15px;pointer-events:none;'+
        'box-shadow:0 6px 20px -6px rgba(0,0,0,.7);transition:opacity .6s ease';
      document.body.appendChild(h);
      setTimeout(function(){ h.style.opacity='0'; }, 3000);
      setTimeout(function(){ if(h.parentNode) h.parentNode.removeChild(h); }, 3700);
    })();
    """.replace("%LBL%", lbl)


class _ModuleApi:
    """Modul penjiresiniň minimal API-si — diňe ýapmak (yza dolanmak) üçin."""
    def __init__(self):
        self.window = None

    def close(self):
        try:
            if self.window:
                self.window.destroy()
        except Exception as e:
            print(f"[webview] module close error: {e}")
        return True


class Api:
    """JS-den çagyrylýan API (window.pywebview.api)."""

    def __init__(self):
        self.lang = "tm"
        self.window = None
        self._child_windows = []
        self._assets = None  # logo / hero suratlary (bir gezek okalýar)
        self._card_imgs = None  # kart modul screenshot-lary (id -> data-URI, keş)
        # Ýerli statiki serwer — HTML modullary http arkaly açýar (ES-module goldawy)
        self._http_port = _start_static_server(BASE_DIR)
        # Synag motory (klassik programma bilen şol bir netije faýly)
        self.quiz = QuizEngine(str(BASE_DIR / "quizzes"))
        self.quiz.load_questions(self.lang)
        self._quiz = []
        self._quiz_start = 0.0
        # Gözleg motory (iki dilli, doly offline) — indeksi arka planda gur
        self.search = SearchEngine(str(BASE_DIR / "docs" / "tm"))
        threading.Thread(target=self.search.build_index, daemon=True).start()

    # ── Doly ekran (F11) ─────────────────────────────────
    def toggle_fullscreen(self):
        try:
            if self.window:
                self.window.toggle_fullscreen()
        except Exception as e:
            print(f"[webview] toggle_fullscreen error: {e}")
        return True

    # ── Programmadan çykyş ───────────────────────────────
    def quit_app(self):
        try:
            for w in list(self._child_windows):
                try:
                    w.destroy()
                except Exception:
                    pass
            if self.window:
                self.window.destroy()
        except Exception as e:
            print(f"[webview] quit error: {e}")
        return True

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
                "img": self._card_img(cid),   # modulyň işläp duran wagtyndaky screenshot-y
            })

        self._ensure_assets()
        return {"nav": nav, "cards": cards,
                "logo": self._assets["logo"], "heroImg": self._assets["heroImg"]}

    def _ensure_assets(self):
        if self._assets is None:
            self._assets = {
                "logo": _img_data_uri(BASE_DIR / "main logo.png"),
                "heroImg": _img_data_uri(BASE_DIR / "main_photo.png"),
            }

    def _card_img(self, cid):
        """Kart üçin modul screenshot-y (app/web/cards/<id>.jpg) — data-URI, keşlenýär."""
        if self._card_imgs is None:
            self._card_imgs = {}
        if cid not in self._card_imgs:
            self._card_imgs[cid] = _img_data_uri(WEB_DIR / "cards" / f"{cid}.jpg")
        return self._card_imgs[cid]

    def _sec_name(self, sid):
        """Menýudaky bölüm ady. Menýuda ýok resminama (mysal
        17_soraglar_jogaplar) üçin boş setir — çig faýl adyny görkezmeýäris."""
        for it in NAV_SECTIONS:
            if it.get("id") == sid:
                tm, ru, en = _labels(it)
                return {"tm": tm, "ru": ru, "en": en}.get(self.lang, tm)
        return ""

    # ── Programma barada ─────────────────────────────────
    def get_about(self):
        # Sada, professional «komanda» görnüşi: diňe rol · çin · at (ýyldyz/wezipe ýok).
        team = {
            "tm": {
                "app_description": t("app_description", "tm"),
                "dev_label": "Işläp düzüji", "dev_rank": "Leýtenant",  "dev_name": "Eziz Ysmailow",
                "sup_label": "Ýolbaşçy",     "sup_rank": "Polkownik",  "sup_name": "Toýly Allanazarow",
            },
            "ru": {
                "app_description": t("app_description", "ru"),
                "dev_label": "Разработчик",  "dev_rank": "Лейтенант",  "dev_name": "Езиз Ысмаилов",
                "sup_label": "Руководитель", "sup_rank": "Полковник",  "sup_name": "Тойлы Алланазаров",
            },
            "en": {
                "app_description": "A digital knowledge center for the FK-2000 system: organized storage and fast retrieval of all key information, and improved personnel readiness through interactive simulators.",
                "dev_label": "Developer",   "dev_rank": "Lieutenant", "dev_name": "Eziz Ysmailow",
                "sup_label": "Supervisor",  "sup_rank": "Colonel",    "sup_name": "Toýly Allanazarow",
            },
        }
        d = dict(team.get(self.lang, team["tm"]))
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
            # Işjeň synag ýok (mysal üçin iki gezek tabşyryldy) — frontend muny
            # habar hökmünde görkezýär, sessiz doňup galmaýar.
            return {"error": True, "message": "işjeň synag tapylmady"}
        try:
            return self._submit_quiz(answers)
        except Exception as e:
            print(f"[webview] submit_quiz şowsuz: {e!r}")
            self._quiz = []
            return {"error": True, "message": str(e)}

    def _submit_quiz(self, answers):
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
                if nm and nm not in weak:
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
        # Doc / synag / dashboard / about baş penjiräniň içinde (JS) görkezilýär —
        # şu ýere diňe HTML modullar (täze webview penjire) gelýär.
        try:
            if section_id == "home":
                return True
            if section_id in HTML_APPS or section_id in RADAR_FILES:
                self._open_html(section_id)
            else:
                print(f"[webview] näbelli HTML bölüm: {section_id}")
        except Exception as e:
            print(f"[webview] navigate('{section_id}') error: {e}")
        return True

    # ── HTML moduly täze webview penjirede aç ────────────
    def _open_html(self, section_id):
        suffix = ""  # ?query / #fragment (deep-link, tumbler src) — faýl ýolundan aýrylýar
        if section_id in HTML_APPS:
            raw = HTML_APPS[section_id]
            m = re.match(r"^([^?#]+)([?#].*)?$", raw)
            rel, suffix = m.group(1), (m.group(2) or "")
            filepath = BASE_DIR / rel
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
        # ES-module modullar üçin http gerek; statiki serwer bolsa http, ýogsa file://
        uri = filepath.as_uri() + suffix
        if self._http_port:
            try:
                rel = filepath.resolve().relative_to(BASE_DIR.resolve()).as_posix()
                uri = f"http://127.0.0.1:{self._http_port}/{rel}{suffix}"
            except Exception:
                pass
        try:
            # In-app: täze webview penjire — baş ekran ýaly DOLY EKRANDA
            mapi = _ModuleApi()
            win = webview.create_window(title, uri, js_api=mapi,
                                        width=1280, height=860, min_size=(900, 600),
                                        fullscreen=True)
            mapi.window = win
            self._child_windows.append(win)
            # Sahypa ýüklenende "← Yza" düwmesini siňdir
            back_js = _back_button_js(self.lang)
            def _inject(*_a):
                try:
                    win.evaluate_js(back_js)
                except Exception as e:
                    print(f"[webview] back-button inject error: {e}")
            try:
                win.events.loaded += _inject
            except Exception:
                _inject()
        except Exception as e:
            # Ätiýaçlyk: brauzerde aç
            print(f"[webview] create_window failed ({e}); brauzerde açylýar")
            import webbrowser
            webbrowser.open(uri)

    def _title(self, section_id):
        for it in NAV_SECTIONS:
            if it.get("id") == section_id:
                tm, ru, en = _labels(it)
                name = {"tm": tm, "ru": ru, "en": en}.get(self.lang, tm)
                return f"FK-2000 — {name}"
        return "FK-2000"


def _warn_webview2_missing():
    """WebView2 ýoklugynda ulanyja düşündirip programmany ýapýar.

    Öňki "klassik Tkinter" ätiýaç interfeýsi aýryldy — indi WebView2 hökmany.
    Ol adatça gurnaýjy (installer) tarapyndan awtomatik gurnalýar; el bilen
    göçürilen bolsa ulanyja gurnamagy maslahat berýäris.
    """
    msg = (
        "Microsoft Edge WebView2 Runtime tapylmady.\n\n"
        "Bu programma işlemek üçin WebView2 Runtime hökmany.\n"
        "Adatça ony gurnaýjy (setup) awtomatik gurýar. Programma el bilen\n"
        "göçürilen bolsa, Microsoft-dan mugt WebView2 Runtime gurnaň:\n"
        "https://go.microsoft.com/fwlink/p/?LinkId=2124701\n\n"
        "Gurnanyňyzdan soň programmany täzeden açyň."
    )
    log("[webview] WebView2 Runtime ýok — programma açylyp bilinmedi")
    try:
        import tkinter as tk
        import tkinter.messagebox as mb
        root = tk.Tk()
        root.withdraw()
        mb.showerror("FK-2000 Bilim Merkezi", msg)
        root.destroy()
    except Exception:
        print(msg)


def launch():
    """Baş sahypa (launcher) penjiresini açýar.

    WebView2 ýok bolsa ulanyja habar berip ýapylýar (klassik interfeýs aýryldy).
    """
    configure_webview2_runtime()   # bukulan motor bar bolsa, ony saýla (öň bolmaly)
    if not webview2_available():
        _warn_webview2_missing()
        return
    configure_webview2_gpu()   # webview.start()-dan öň bolmaly
    api = Api()
    index = WEB_DIR / "home.html"
    window = webview.create_window(
        "FK-2000 Bilim Merkezi",
        str(index),
        js_api=api,
        width=1380, height=880,
        min_size=(1100, 700),
        fullscreen=True,   # ministr demosy üçin doly ekran (F11/Esc bilen geçilýär)
    )
    api.window = window

    # PyInstaller splash ekrany — baş penjire görkezilende ýap (diňe .exe-de bar)
    def _close_splash(*_a):
        try:
            import pyi_splash
            pyi_splash.close()
        except Exception:
            pass
    try:
        window.events.shown += _close_splash
    except Exception:
        _close_splash()

    try:
        window.events.loaded += _log_gpu_info
    except Exception:
        pass

    # Windows-da Edge WebView2 (Chromium) — ähli effektler işleýär
    webview.start()


_GPU_PROBE_JS = """
(function(){
  try{
    var c = document.createElement('canvas');
    var gl = c.getContext('webgl2') || c.getContext('webgl');
    if(!gl) return 'WebGL YOK';
    var d = gl.getExtension('WEBGL_debug_renderer_info');
    return d ? gl.getParameter(d.UNMASKED_RENDERER_WEBGL)
             : gl.getParameter(gl.RENDERER);
  }catch(e){ return 'probe error: ' + e; }
})()
"""


def _log_gpu_info(window):
    """Haýsy render motory hakykatda ulanylýar? SwiftShader = programma arkaly
    (GPU işlänok) → 3D doňýar. Muny log faýla ýazýarys, näsazlyk gözlemek üçin."""
    try:
        renderer = window.evaluate_js(_GPU_PROBE_JS)
    except Exception as e:
        renderer = f"probe şowsuz: {e!r}"
    soft = any(k in str(renderer) for k in ("SwiftShader", "Software", "llvmpipe"))
    log(f"[gpu] renderer: {renderer}" + ("  <- PROGRAMMA ARKALY (haýal!)" if soft else ""))
