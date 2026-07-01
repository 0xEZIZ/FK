"""
FK-2000 Bilim Merkezi — Gözleg motory (iki dilli, doly offline)
================================================================
Türkmençe (docs/tm) we Rusça (docs/ru) dokumentleriniň HEMMESINI
indeksleýär — uly bilim bazasy. Sorag diline görä (kiril→ru, latyn→tm)
jogap berýär. LLM/internet GEREK DÄL.

Hil üçin esasy usullar (hemmesi lokal):
  • Söz-derejeli kök/PREFIKS gabatlaşma ("aralyk" ↔ "aralygy", "ракета"
    ↔ "ракеты") — agglutinatiw goşulmalary tutýar.
  • IDF agramlandyrma — seýrek/spesifik sözler agyr bahalanýar.
  • COVERAGE bonusy — soragyň näçe sözüni örtýän setir öňe çykýar
    (mysal: "raketanyň aralygy" → hem raketa hem aralyk bar setir ýeňýär).
  • Faýl-ady tematiki bonus + sözbaşy bonusy.
  • San/ölçeg soraglary üçin sanly setirlere bonus.
  • RU/translit → TM termin köprüsi (_SYNONYMS) — ulanyjy rusça pikirlände.
Thread-safe: build_index aýratyn thread-de çagyrylyp bilýär.
"""

import re
import math
import threading
from pathlib import Path

# Türkmençe → Latin we ulanyjy digraflary (ş→"sh", ç→"ch")
_REPLACEMENTS = {'ş': 's', 'ç': 'c', 'ý': 'y', 'ž': 'z',
                 'ä': 'a', 'ö': 'o', 'ü': 'u', 'ň': 'n'}
_DIGRAPHS = {'sh': 's', 'ch': 'c', 'zh': 'z', 'gh': 'g'}
_CYRILLIC_RE = re.compile(r'[а-яёА-ЯЁ]')
_WORD_RE = re.compile(r'\w+', re.UNICODE)


class SearchEngine:
    """Iki dilli, doly offline Markdown gözleg + dokument jogaby."""

    def __init__(self, docs_dir: str):
        self.docs_dir = Path(docs_dir)
        self._index: list[dict] = []
        self._lock = threading.Lock()

    # ── Dil kömekçileri ───────────────────────────────────────
    @staticmethod
    def detect_lang(text: str) -> str:
        """Sorag dilini anyklaýar: kiril harp bar bolsa 'ru', ýogsa 'tm'."""
        return "ru" if _CYRILLIC_RE.search(text or "") else "tm"

    def _docs_root(self) -> Path:
        """docs/tm ýa docs/ru berilse-de, esasy docs/ papkasyny tapýar."""
        root = self.docs_dir
        if root.name in ("tm", "ru"):
            root = root.parent
        return root

    @classmethod
    def _normalize(cls, s: str) -> str:
        """Kiçi harp + Türkmençe/digraf normallaşdyryş (kiril degmeýär)."""
        s = s.lower()
        for tk_char, lat_char in _REPLACEMENTS.items():
            s = s.replace(tk_char, lat_char)
        for di, lat_char in _DIGRAPHS.items():
            s = s.replace(di, lat_char)
        return s

    @staticmethod
    def _tokenize(text_normalized: str) -> set:
        """Normallaşdyrylan tekstden >=2 harply söz toplumyny çykarýar."""
        return {w for w in _WORD_RE.findall(text_normalized) if len(w) >= 2}

    # ── Indeks gurmak (iki dil) ───────────────────────────────
    def build_index(self):
        """docs/tm we docs/ru faýllaryndan indeks gurýar (thread-safe)."""
        root = self._docs_root()
        lang_dirs: list[tuple[str, Path]] = []
        for lg in ("tm", "ru"):
            d = root / lg
            if d.is_dir():
                lang_dirs.append((lg, d))
        # Ätiýaçlyk: dil papkalary tapylmasa, berlen docs_dir-iň özüni ulan
        if not lang_dirs and self.docs_dir.is_dir():
            guess = self.docs_dir.name if self.docs_dir.name in ("tm", "ru") else "tm"
            lang_dirs.append((guess, self.docs_dir))

        new_index: list[dict] = []
        for lang, d in lang_dirs:
            for md_file in sorted(d.glob("*.md")):
                self._index_file(md_file, lang, new_index)

        with self._lock:
            self._index = new_index
            try:
                print(f"Gozleg indeksi guruldy: {len(new_index)} setir "
                      f"({len(lang_dirs)} dil)")
            except Exception:
                pass

    def _index_file(self, md_file: Path, lang: str, out: list) -> None:
        """Bir Markdown faýly setir-setir indeksleýär."""
        section_id = md_file.stem
        current_heading = ""
        try:
            with open(md_file, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    stripped = line.strip()
                    if stripped.startswith('#'):
                        current_heading = stripped.lstrip('#').strip()

                    if not (stripped
                            and not stripped.startswith('![')
                            and not stripped.startswith('---')
                            and not stripped.startswith('|---')
                            and len(stripped) > 3):
                        continue
                    if stripped.startswith('```'):
                        continue

                    display_text = stripped
                    # Tablisa setiri: bölüjini geç, maglumat setirini arassala
                    if stripped.startswith('|') and stripped.endswith('|'):
                        inner = stripped.strip('|')
                        core = (inner.replace('|', '').replace('-', '')
                                .replace(':', '').strip())
                        if not core:
                            continue
                        cells = [c.strip().strip('*').strip()
                                 for c in inner.split('|')]
                        cells = [c for c in cells if c]
                        display_text = ' — '.join(cells)
                        if len(display_text) <= 3:
                            continue

                    text_normalized = self._normalize(display_text)
                    out.append({
                        "file": md_file.name,
                        "lang": lang,
                        "section_id": section_id,
                        "heading": current_heading,
                        "text": display_text,
                        "text_normalized": text_normalized,
                        "tokens": self._tokenize(text_normalized),
                        "line_num": line_num,
                    })
        except Exception as e:
            print(f"Faýl okap bolmady {md_file.name}: {e}")

    # ── Söz gabatlaşma (kök/prefiks) ──────────────────────────
    @staticmethod
    def _common_prefix_len(a: str, b: str) -> int:
        n = len(a) if len(a) < len(b) else len(b)
        i = 0
        while i < n and a[i] == b[i]:
            i += 1
        return i

    @classmethod
    def _match_words(cls, qwords: list, token_set: set) -> list:
        """qwords-dan token toplumyna takyk ÝA kök boýunça gabat gelýänler.

        Umumy prefiks (kök) boýunça deňeşdirýär — türkmen çekimsiz çalşygyny
        tutýar: "aralyk" ↔ "aralygy" (umumy "araly"), "raketa" ↔ "raketanyn",
        "ракета" ↔ "ракеты". Iň azyndan 4 harp umumy kök gerek we ol gysga
        sözüň esasy bölegini örtmeli (galp gabatlaşmany azaltmak üçin).
        """
        matched = []
        for qw in qwords:
            if qw in token_set:
                matched.append(qw)
                continue
            hit = False
            for tw in token_set:
                cp = cls._common_prefix_len(qw, tw)
                shorter = len(qw) if len(qw) < len(tw) else len(tw)
                if cp >= 4 and cp >= shorter - 2:
                    hit = True
                    break
            if hit:
                matched.append(qw)
        return matched

    # ── Setir gözleg (netije kartlary üçin) ───────────────────
    def search(self, query: str, max_results: int = 30,
               lang: str | None = None) -> list[dict]:
        """Sorag sözleri boýunça gabat gelýän setirleri gaýtarýar (lang-aware)."""
        if not query or len(query) < 2:
            return []
        if lang is None:
            lang = self.detect_lang(query)

        qwords = self._query_words(query)
        if not qwords:
            return []

        with self._lock:
            snapshot = [e for e in self._index if e.get("lang") == lang]
        if not snapshot:  # ätiýaçlyk: şol dil ýok bolsa hemmesini al
            with self._lock:
                snapshot = list(self._index)

        scored: list[tuple[int, dict, set]] = []
        for entry in snapshot:
            m = self._match_words(qwords, entry["tokens"])
            if m:
                scored.append((len(set(m)), entry, set(m)))
        scored.sort(key=lambda x: -x[0])

        results: list[dict] = []
        seen: set = set()
        for _, entry, _mset in scored:
            key = (entry["file"], entry["line_num"])
            if key in seen:
                continue
            seen.add(key)
            results.append({
                "file": entry["file"],
                "lang": entry.get("lang", lang),
                "section_id": entry["section_id"],
                "heading": entry["heading"],
                "snippet": self._snippet(entry, qwords),
                "line_num": entry["line_num"],
                "query": query,
            })
            if len(results) >= max_results:
                break
        return results

    def _snippet(self, entry: dict, qwords: list) -> str:
        """Tapylan sözüň daşyndan gysga öňgörkeziş döredýär."""
        text = entry["text"]
        norm = entry.get("text_normalized") or text.lower()
        idx = -1
        for qw in qwords:
            p = norm.find(qw)
            if p != -1 and (idx == -1 or p < idx):
                idx = p
        if idx < 0:
            idx = 0
        start = max(0, idx - 40)
        end = min(len(text), idx + 60)
        snippet = text[start:end]
        if start > 0:
            snippet = "..." + snippet
        if end < len(text):
            snippet = snippet + "..."
        return snippet

    # ── Retrieval kömekçileri ─────────────────────────────────
    _STOPWORDS = {
        "nace", "nache", "naçe", "name", "näme", "nahili", "nähili", "haysy",
        "haýsy", "ucin", "üçin", "bilen", "yada", "ýa-da", "diyip", "diýip",
        "yadyma", "dusenok", "düşenok", "hacan", "haçan", "nirede",
        "bolar", "bolarmy", "bolanda", "bolup", "bolsa", "shol", "shu",
        "bular", "olar", "men", "sen", "biz", "siz", "hem", "yagny", "emma",
        "yone", "edil", "bir", "sany", "hem-de", "ya-da", "barmy", "bardyr",
        "naceday", "näçeday", "munda", "munuň", "bolyar", "bolýar",
        "что", "как", "сколько", "какой", "какая", "какие", "где", "когда",
        "для", "это", "был", "его", "так", "или", "при", "под", "над",
        "может", "ли", "есть", "имеет", "чем", "этот", "эта",
        "the", "and", "for", "what", "how", "much", "many", "does", "can",
    }

    _SYNONYMS = {
        # Ölçeg / parametr
        "dalnost": "aralyk", "dalnosty": "aralyk", "dalnosti": "aralyk",
        "distancia": "aralyk", "rasstoyanie": "aralyk",
        "vysota": "beyiklik", "vysoty": "beyiklik", "vysote": "beyiklik",
        "skorost": "tizlik", "skorosty": "tizlik", "skorosti": "tizlik",
        "ves": "agram", "massa": "agram", "massy": "agram",
        "dlina": "uzynlyk", "dliny": "uzynlyk", "shirina": "ini",
        "vysokiy": "yokary", "ugol": "burc", "ugla": "burc", "azimut": "azimut",
        "chastota": "yygylyk", "chastoty": "yygylyk",
        "moshnost": "kuwwat", "moshnosti": "kuwwat",
        "naprjazenie": "naprjazenie", "napryazhenie": "naprjazenie",
        "tok": "tok", "temperatura": "temperatura", "diapazon": "diapazon",
        "razmer": "olceg", "razmery": "olceg", "gabarit": "olceg",
        "davlenie": "basys", "moshchnost": "kuwwat",
        # Tehnika atlary / abbreviaturalar
        "rlsn": "rls", "rlso": "rls", "рлсн": "рлс", "рлсо": "рлс",
        "boevoy": "sowes", "boevaya": "sowes", "boevoye": "sowes",
        "mashina": "masyn", "mashiny": "masyn", "bm": "sm",
        "raketa": "raketa", "rakety": "raketa", "raket": "raketa",
        "pushka": "puska", "pushki": "puska", "top": "puska",
        "snaryad": "snaryad", "snaryady": "snaryad",
        "cel": "nysana", "celi": "nysana", "tsel": "nysana", "tseli": "nysana",
        "pusk": "goyberis", "puska": "goyberis",
        "antenna": "antenna", "antenny": "antenna",
        "shassi": "sassi", "shassis": "sassi", "dvigatel": "hereketlendiriji",
        "kabina": "kabina", "ekipazh": "ekipaz", "komplekt": "toplum",
        "kompleks": "toplum", "zrpk": "zrtt", "zrk": "zrt",
        "pitanie": "elektrik", "elektropitanie": "elektrik",
        "toplivo": "yangyc", "generator": "generator",
        # Hereketler / hadysalar
        "obnaruzhenie": "ysgar", "soprovozhdenie": "yzarlama",
        "navedenie": "gonukdir", "zahvat": "ele gecir",
        "strelba": "atys", "vystrel": "atys", "perehvat": "tutmak",
        "upravlenie": "dolandyrys", "rabota": "is",
        # Nyşan kysymlary / zonalar
        "dron": "pua", "bpla": "pua", "bespilotnik": "pua",
        "zona": "zolag", "porazheni": "edis", "porazeni": "edis",
        "vertolet": "dikucar", "samolet": "ucar", "bomba": "bomba",
        "kryla": "ganatly", "krylataya": "ganatly",
    }

    def _query_words(self, query: str) -> list:
        """Soragy gözleg sözlerine öwürýär (stopword aýyr + sinonim köprüsi)."""
        raw_words = _WORD_RE.findall(self._normalize(query))
        stop = {self._normalize(w) for w in self._STOPWORDS}
        words = [w for w in raw_words if len(w) >= 3 and w not in stop]
        if not words:
            words = [w for w in raw_words if len(w) >= 2] or [self._normalize(query)]
        expanded = list(words)
        for w in words:
            syn = self._SYNONYMS.get(w)
            if syn is None:
                for key, val in self._SYNONYMS.items():
                    if len(key) >= 4 and w.startswith(key):
                        syn = val
                        break
            if not syn or syn in expanded:
                continue
            # Sinonim eýýäm bar sözüň köki bilen gabat gelse (mysal:
            # "raketanyn" → syn "raketa") goşma — subýekte goşa agram bermez,
            # esasy mazmun sözi basylyp galmaz. Diňe HAKYKY köpri sinonimleri
            # (mysal: "dalnost" → "aralyk") goşulýar.
            redundant = any(self._common_prefix_len(syn, ew) >= 4
                            for ew in expanded)
            if not redundant:
                expanded.append(syn)
        return list(dict.fromkeys(expanded))

    def _file_term(self, section_id: str) -> str:
        """Faýl adyndan mowzuk sözlerini çykarýar (öňündäki nomeri aýyrýar)."""
        raw = re.sub(r'^\d+\w?_?', '', section_id or '')
        return self._normalize(raw.replace('_', ' '))

    # San/ölçeg niýet sözleri
    _INTENT_WORDS = ('nace', 'skolko', 'kanca', 'uzakl', 'aral', 'dalnost',
                     'tizlik', 'skorost', 'beyik', 'vysot', 'agram', 'massa',
                     'olceg', 'razmer', 'kuwwat', 'moshn', 'naprjaz',
                     'temperatura', 'diapazon', 'yygylyk', 'chastot', 'gabarit',
                     'uzynlyk', 'ini', 'burc', 'wagt', 'vremya')
    _NUM_RE = re.compile(r'\d')
    _UNIT_RE = re.compile(
        r'\d\s?(km|m/s|mm|kg|km²|km2|m²|metr|sm|%|ghz|mhz|hz|kw|kv|tonna|'
        r'sany|°|grad|dbm|vt|км|кг|мм|м/с|мрад|т\b)')

    # ── Esasy: dokumentden jogap (doly offline, iki dilli) ────
    def local_answer(self, query: str, max_lines: int = 3,
                     lang: str | None = None) -> list:
        """Soraga dokumentlerden iň gabat gelýän jogap setirlerini gaýtarýar.

        LLM-siz, doly lokal. lang berilmese soragdan anyklanýar.
        Netije: [{"heading","text","section_id","file","lang"}].
        """
        if lang is None:
            lang = self.detect_lang(query)
        qwords = self._query_words(query)
        if not qwords:
            return []

        with self._lock:
            snapshot = [e for e in self._index if e.get("lang") == lang]
        if not snapshot:
            with self._lock:
                snapshot = list(self._index)
        n_docs = len(snapshot)
        if not n_docs:
            return []

        # 1) Gabat gelýän setirler + document frequency
        df: dict = {}
        matched: list[tuple[dict, list]] = []
        for entry in snapshot:
            m = self._match_words(qwords, entry["tokens"])
            if m:
                for w in set(m):
                    df[w] = df.get(w, 0) + 1
                matched.append((entry, m))
        if not matched:
            return []

        idf = {w: math.log(1 + n_docs / (1 + df.get(w, 0))) for w in qwords}

        qn = self._normalize(query)
        wants_number = ('?' in query) or any(t in qn for t in self._INTENT_WORDS)
        n_q = len(qwords)

        # Niýet/maksat soragy ("esasy niýetlenişi", "näme üçin", "назначение")
        purpose_query = any(p in qn for p in self._PURPOSE_Q)
        # Soragdaky subýekt (rlsn/rlso) — dogry faýla gönükdirmek üçin
        q_subjects = {v for k, v in self._SUBJECTS.items() if k in qn}

        scored: list[tuple[float, dict]] = []
        for entry, m in matched:
            distinct = set(m)
            s = sum(idf[w] for w in distinct)
            # COVERAGE: soragyň näçe sözüni örtýär (esasy signal)
            coverage = len(distinct) / n_q
            s += coverage * 4.0
            # Sözbaşyda gabat gelse goşmaça
            heading_norm = self._normalize(entry.get("heading", ""))
            for w in distinct:
                if w in heading_norm:
                    s += idf[w] * 0.5
            # Faýl-mowzuk bonusy (binary, bir gezek)
            fterm = self._file_term(entry.get("section_id", ""))
            if any(len(w) >= 3 and w in fterm for w in distinct):
                s += 2.5
            tl = entry["text"].lower()
            tlnorm = self._normalize(entry["text"])
            tlen = len(entry["text"])
            # Subýekt-faýl gabatlygy: "rlso" soragy 06_rlso faýlyna gönükdirilýär,
            # "rlsn" → 05_rlsn. Nädogry radar faýly jezalandyrylýar.
            sid = (entry.get("section_id", "") or "").lower()
            subj_ok = (not q_subjects) or any(v in sid for v in q_subjects)
            if q_subjects:
                if any(v in sid for v in q_subjects):
                    s += 6.0
                elif 'rlsn' in sid or 'rlso' in sid:
                    s -= 6.0
            # Niýet/maksat soragy üçin: "Umumy maglumat / Назначение" bölümini
            # we "niýetlenen / предназначен / служит" prosa setirlerini öňe çykar
            if purpose_query:
                if any(mk in tlnorm for mk in self._PURPOSE_MARK):
                    s += 3.0
                # Intro/назначение sözbaşysy — diňe degişli faýlda boost berilýär
                if subj_ok and any(hk in heading_norm for hk in self._PURPOSE_HEAD):
                    s += 8.0
                # Tehniki hyzmat / ulanyş bölümleri esasy niýet däl
                if any(neg in heading_norm for neg in self._PURPOSE_NEG):
                    s -= 8.0
                # Resminamanyň başyndaky abzaslar (intro = esasy niýet) güýçli öňe
                # — käbir resminamada "Umumy maglumat" # başlyk däl (ýönekeý tekst)
                if subj_ok:
                    s += max(0.0, 8.0 - entry.get("line_num", 999) / 10.0)
                if self._UNIT_RE.search(tl) and tlen < 60:
                    s -= 2.0
            # San/ölçeg soragy üçin sanly/birlikli setirler öňe
            if wants_number:
                if self._NUM_RE.search(tl):
                    s += 1.2
                    if self._UNIT_RE.search(tl):
                        s += 1.8
                        # Gysga spesifikasiýa setiri (mysal: "aralyk: ≥ 26 km")
                        if tlen <= 140:
                            s += 2.5
            # Aşa uzyn enumerasiýa setirleri köplenç anyk jogap däl
            # (ýöne niýet soragynda doly sözlem gerek — jezalandyrmaýarys)
            if tlen > 220 and not purpose_query:
                s -= 1.5
            scored.append((s, entry))
        scored.sort(key=lambda x: -x[0])

        # Her bölümden (heading) DIŇE BIR jogap — "bulam-bujar" bolmaz —
        # we setir däl-de, faýldan bitewi abzas görkezilýär.
        out: list = []
        seen_sec: set = set()
        for _, entry in scored:
            sec_key = (entry.get("file", ""), entry.get("heading", ""))
            if sec_key in seen_sec:
                continue
            text = self._coherent_snippet(entry)
            if not text:
                continue
            seen_sec.add(sec_key)
            out.append({
                "heading": entry.get("heading", ""),
                "text": text,
                "section_id": entry.get("section_id", ""),
                "file": entry.get("file", ""),
                "lang": entry.get("lang", lang),
            })
            if len(out) >= max_lines:
                break
        return out

    # Niýet/maksat soragyny tanaýan sözler we abzas belgileri
    _PURPOSE_Q = ('niyet', 'esasy', 'naznach', 'prednaznach', 'wezipe',
                  'maksat', 'funks', 'rol ', 'name uc', 'предназнач', 'назначен')
    _PURPOSE_MARK = ('prednaznach', 'niyetlen', 'wezipe', 'maksat',
                     'amala asyr', 'upjun', 'mumkincilik ber', 'предназнач',
                     'назначен', 'служит', 'обеспечивает', 'осуществляет',
                     'выполняет', 'является', 'позволяет')
    # Intro/maksat sözbaşylary (boost) we tehniki-hyzmat sözbaşylary (jeza)
    _PURPOSE_HEAD = ('umumy maglumat', 'umumy', 'naznach', 'назначен',
                     'общие свед', 'обще свед', 'niyet')
    _PURPOSE_NEG = ('tehniki hyzmat', 'ulanys', 'эксплуатац', 'обслужив',
                    'barlag tertib', 'hyzmaty')
    # Soragdaky subýekt → faýl bölümi (latyn + kiril)
    _SUBJECTS = {'rlsn': 'rlsn', 'rlso': 'rlso', 'рлсн': 'rlsn', 'рлсо': 'rlso'}

    def _coherent_snippet(self, entry: dict, max_lines: int = 4,
                          max_chars: int = 340) -> str:
        """Faýldan gabat gelen setirden başlap bitewi abzas ýygnaýar.

        Setir-setir bölek däl-de, okalýan doly jogap (suratlar/tablisa
        bölüjiler taşlanýar, indiki sözbaşyda durýar).
        """
        root = self._docs_root()
        lg = entry.get("lang", "")
        fname = entry.get("file", "")
        ln0 = entry.get("line_num", 0) - 1
        try:
            lines = (root / lg / fname).read_text(encoding="utf-8").splitlines()
        except Exception:
            return entry.get("text", "").strip()
        if ln0 < 0 or ln0 >= len(lines):
            return entry.get("text", "").strip()

        parts: list[str] = []
        total = 0
        i = ln0
        while i < len(lines) and len(parts) < max_lines:
            raw = lines[i].strip()
            i += 1
            if not raw:
                # Boş setir: doly sözlem ýygnalýança (≥40 simwol) dowam et —
                # başlyk + soňky abzasy birikdirmek üçin
                if parts and total >= 40:
                    break
                continue
            if raw.startswith('!['):
                continue           # surat
            if set(raw) <= set('|:-= '):
                continue           # tablisa bölüji / çyzyk
            if raw.startswith('#'):
                if parts and total >= 40:
                    break          # indiki sözbaşy → dur
                raw = raw.lstrip('#').strip()
            # Bölüm bellikleri ("ГЛАВА1", "BAB 2", "UMUMY MAGLUMATLAR" ...) —
            # bularyň özi jogap däl, hakyky abzasa geçýäris
            low = raw.lower()
            if (re.match(r'^(глава|bab|раздел|часть|bölüm|bolum)\b', low)
                    or (raw.isupper() and len(raw) < 45)):
                continue
            if raw.startswith('|') and raw.endswith('|'):
                cells = [c.strip().strip('*').strip()
                         for c in raw.strip('|').split('|')]
                cells = [c for c in cells if c]
                raw = ' — '.join(cells)
            raw = raw.replace('**', '').replace('`', '').strip()
            if len(raw) < 2:
                continue
            parts.append(raw)
            total += len(raw)
            if total >= max_chars:
                break
        text = ' '.join(parts).strip()
        return text or entry.get("text", "").strip()

    # ── RAG kontekst (zerur bolsa bulut LLM üçin; lang-aware) ──
    def get_context(self, query: str, max_chars: int = 9000, window: int = 3,
                    lang: str | None = None) -> str:
        """Soraga degişli dokument böleklerini birikdirilen tekst görnüşinde."""
        if lang is None:
            lang = self.detect_lang(query)
        qwords = self._query_words(query)
        with self._lock:
            snapshot = [e for e in self._index if e.get("lang") == lang]
        if not snapshot:
            with self._lock:
                snapshot = list(self._index)
        n_docs = len(snapshot)
        if n_docs == 0 or not qwords:
            return ""

        df: dict = {}
        matched_entries: list[tuple[dict, list]] = []
        for entry in snapshot:
            m = self._match_words(qwords, entry["tokens"])
            if m:
                for w in set(m):
                    df[w] = df.get(w, 0) + 1
                matched_entries.append((entry, m))
        if not matched_entries:
            return ""
        idf = {w: math.log(1 + n_docs / (1 + df.get(w, 0))) for w in qwords}

        root = self._docs_root()
        file_cache: dict[str, list] = {}

        def get_lines(lg: str, fname: str) -> list:
            ck = f"{lg}/{fname}"
            if ck not in file_cache:
                try:
                    file_cache[ck] = (root / lg / fname).read_text(
                        encoding="utf-8").splitlines()
                except Exception:
                    file_cache[ck] = []
            return file_cache[ck]

        n_q = len(qwords)
        scored: list[tuple[float, dict]] = []
        for entry, m in matched_entries:
            distinct = set(m)
            s = sum(idf[w] for w in distinct) + (len(distinct) / n_q) * 4.0
            fterm = self._file_term(entry.get("section_id", ""))
            if any(len(w) >= 3 and w in fterm for w in distinct):
                s += 2.5
            scored.append((s, entry))
        scored.sort(key=lambda x: -x[0])

        used: set = set()
        blocks: list[str] = []
        total = 0
        for s, entry in scored:
            if total >= max_chars:
                break
            flines = get_lines(entry.get("lang", lang), entry["file"])
            if not flines:
                continue
            c = entry["line_num"] - 1
            lo = max(0, c - window)
            hi = min(len(flines), c + window + 1)
            parts = []
            for i in range(lo, hi):
                if (entry["file"], i) in used or not flines[i].strip():
                    continue
                parts.append(flines[i].rstrip())
                used.add((entry["file"], i))
            if parts:
                block = f"### {entry['file']}\n" + "\n".join(parts)
                blocks.append(block)
                total += len(block)
        return "\n\n".join(blocks)[:max_chars]

    @property
    def total_entries(self) -> int:
        with self._lock:
            return len(self._index)
