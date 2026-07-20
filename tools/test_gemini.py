import os
import re
from pathlib import Path
import google.generativeai as genai
import time
import envload  # .env-i ýükleýär

API_KEY = os.environ.get("GEMINI_API_KEY", "")
genai.configure(api_key=API_KEY)

model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction="Translate to Turkmen. Keep Markdown."
)

def test_translate():
    content = "# Привет\nЭто тест."
    print("Sending to Gemini...")
    response = model.generate_content(content)
    print("Response received:")
    print(response.text)

if __name__ == "__main__":
    test_translate()
