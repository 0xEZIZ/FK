"""
FK-2000 Bilim Merkezi — AI kömekçi (RAG)
=========================================
Diňe dokumentlere esaslanyp soraglara adam dilinde jogap berýär.
Gemini API + açar rotasiýasy (biriniň limiti dolsa beýlekisine geçýär).

RAG (retrieval-augmented generation):
  1. SearchEngine.get_context() degişli dokument böleklerini tapýar;
  2. Şol bölekler + sorag Gemini-a iberilýär;
  3. Gemini diňe şol konteksde esaslanyp jogap ýazýar.
"""

import os
import sys
import threading

# Repo kökündäki .env-i ýükle (açarlar şondan okalýar)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    import envload  # noqa: F401
except ImportError:
    pass

# Açarlar .env / gurşaw üýtgeýjisinden okalýar (limit doly bolsa rotasiýa).
# GEMINI_API_KEYS="açar1,açar2,..." görnüşinde kesgitle.
API_KEYS = [k.strip() for k in os.environ.get("GEMINI_API_KEYS", "").split(",") if k.strip()]

# lite: has ýokary mugt kwota we çalt — ekstraktiw Q&A üçin ýeterlik
MODEL_NAME = "models/gemini-flash-lite-latest"

_GENERATION_CONFIG = {
    "temperature": 0.2,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 1024,
}

_SAFETY_SETTINGS = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
]

# Dil boýunça "tapylmady" jogaby we görkezmeler
_LANG = {
    "tm": {
        "lang_name": "türkmen",
        "not_found": "Bu sorag boýunça dokumentlerde maglumat tapylmady.",
        "no_lib": ("AI kömekçi üçin 'google-generativeai' kitaphanasy gurnalmaly:\n"
                   "    pip install google-generativeai"),
        "error": "AI jogap alyp bolmady. Internet birikmesini barlaň.",
    },
    "ru": {
        "lang_name": "русском",
        "not_found": "По этому запросу информация в документах не найдена.",
        "no_lib": ("Для AI-помощника нужно установить 'google-generativeai':\n"
                   "    pip install google-generativeai"),
        "error": "Не удалось получить ответ AI. Проверьте подключение к интернету.",
    },
}


def _build_prompt(question: str, context: str, lang_name: str) -> str:
    return (
        "Sen FK-2000 harby tehnikasy boýunça bilim merkeziniň kömekçisisiň. "
        f"Aşakdaky DOKUMENT böleklerine GÖRÄ ulanyjynyň soragyna {lang_name} dilinde jogap ber.\n\n"
        "Berk düzgünler:\n"
        "1. DIŇE aşakdaky DOKUMENT mazmunyna esaslan. Daşardan maglumat oýlap tapma.\n"
        "2. Jogaby dokumentdäki maglumatlardan göni ýa-da olary baglap (netije çykaryp) "
        "ber. Mysal: dokument '4 nyşana 8 raketa' diýse, 'bir nyşana näçe raketa' "
        "soragyna şol fakty getirip jogap ber. Diňe asla degişli maglumat ýok bolsa, "
        "JOGABYŇ HÖKMANY diňe şu söz bolsun: Bu maglumat dokumentlerde tapylmady.\n"
        "3. Deňeşdirme/tapawut soraglarynda (mysal: 'RLSN we RLSO näme tapawudy'), "
        "dokumentde her zadyň wezipesine/häsiýetine esaslanyp tapawudyny düşündir. "
        "Eger biri 'gözleg/anyklaýyş', beýlekisi 'gönükdiriş' diýen ýaly tapawut bar bolsa, şony aýt.\n"
        "4. Diňe jogabyň özüni ýaz. Sebäp, öz pikiriňi GOŞMA.\n"
        f"5. Jogaby DIŇE {lang_name} dilinde ber, iňlisçe ýazma.\n"
        "6. Jogaby gysga we anyk ber. San/ölçeg soralsa, takyk sany ýaz.\n"
        "7. Ulanyjy rusça/latyn ýazsa-da (mysal: RLSN, dalnost), dokumentdäki "
        "degişli türkmençe adalgany (mysal: RLS, aralyk) ulanyp jogap ber.\n\n"
        f"=== DOKUMENT ===\n{context}\n=== DOKUMENT SOŇY ===\n\n"
        f"SORAG: {question}\n\nJOGAP:"
    )


class AIAssistant:
    """Gemini esasly RAG kömekçi (thread-safe açar rotasiýasy bilen)."""

    def __init__(self):
        self._key_index = 0
        self._lock = threading.Lock()

    def answer(self, question: str, context: str, lang: str = "tm"):
        """Soraga dokumentlere esaslanyp jogap gaýtarýar.

        Gaýtarýar:
          - str  → AI jogaby (ýa-da kontekst boş bolsa "tapylmady" habary);
          - None → internet/kitaphana/kwota şowsuz (çagyryjy lokal jogaba geçsin).
        """
        strings = _LANG.get(lang, _LANG["tm"])

        if not context or not context.strip():
            return strings["not_found"]

        try:
            import google.generativeai as genai
        except ImportError:
            return None  # kitaphana ýok — lokal ätiýaçlyga geç

        prompt = _build_prompt(question, context, strings["lang_name"])

        # Açarlary nobatma-nobat synap gör (limit/ýalňyşlyk bolsa indikisine geç)
        with self._lock:
            start = self._key_index

        last_error = None
        for offset in range(len(API_KEYS)):
            idx = (start + offset) % len(API_KEYS)
            try:
                genai.configure(api_key=API_KEYS[idx])
                model = genai.GenerativeModel(
                    model_name=MODEL_NAME,
                    generation_config=_GENERATION_CONFIG,
                    safety_settings=_SAFETY_SETTINGS,
                )
                response = model.generate_content(prompt)
                text = (getattr(response, "text", "") or "").strip()
                if text:
                    # Işleýän açary ýatda sakla
                    with self._lock:
                        self._key_index = idx
                    return text
            except Exception as e:
                last_error = e
                continue

        print(f"[AI] Ähli açarlar şowsuz: {last_error}")
        return None  # ähli açarlar şowsuz — lokal ätiýaçlyga geç
