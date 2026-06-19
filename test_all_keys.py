import os
import google.generativeai as genai
import time
import envload  # .env-i ýükleýär

# GEMINI_API_KEYS="açar1,açar2,..." görnüşinde .env / gurşawda kesgitle.
API_KEYS = [k.strip() for k in os.environ.get("GEMINI_API_KEYS", "").split(",") if k.strip()]

test_chunk = "Привет, мир! Это технический тест."

for i, key in enumerate(API_KEYS):
    print(f"Testing Key {i+1}: {key[:10]}...")
    try:
        genai.configure(api_key=key)
        model = genai.GenerativeModel("models/gemini-1.5-flash")
        response = model.generate_content(test_chunk)
        if response and response.text:
            print(f"  [OK] Response: {response.text.strip()}")
        else:
            print(f"  [!] Empty response")
    except Exception as e:
        print(f"  [FAIL] Error: {e}")
    print("-" * 20)
    time.sleep(2)
