import os
import google.generativeai as genai
import re
import envload  # .env-i ýükleýär

API_KEY = os.environ.get("GEMINI_API_KEY", "")
genai.configure(api_key=API_KEY)

model = genai.GenerativeModel(
    model_name="models/gemini-flash-latest",
    system_instruction=(
        "Siz professional terjimeçi we harby ekspert. "
        "Rus dilindäki tehniki/harby tekstleri türkmen diline örän takyk we grammatiki taýdan kämil terjime ediň. "
        "MÖHÜM DÜZGÜNLER:\n"
        "1. Diňe terjime edilen teksti gaýtaryň.\n"
        "2. Markdown formatyny we surat ýollaryny üýtgetmäň.\n"
        "3. Harby adalgalary (raketa, radar, şassi we ş.m.) iň dogry türkmençe terminler bilen ulanyň.\n"
        "4. Sözlemleriň grammatiki gurluşy tebigy we düşnükli bolsun."
    )
)

test_chunk = """
Вооруженный вертолет
ЭПР：5m2
Типичная скорость полета：0m/s～110m/s
Максимальная перегрузка маневра: 3,5
"""

response = model.generate_content(test_chunk)
print("--- RESPONSE START ---")
print(response.text)
print("--- RESPONSE END ---")
