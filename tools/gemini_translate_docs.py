import os
import re
import time
from pathlib import Path
import google.generativeai as genai
import sys
import io
import envload  # .env-i ýükleýär

# API açarlar .env / gurşaw üýtgeýjisinden okalýar (limit dolsa rotasiýa).
# GEMINI_API_KEYS="açar1,açar2,..." görnüşinde kesgitle.
API_KEYS = [k.strip() for k in os.environ.get("GEMINI_API_KEYS", "").split(",") if k.strip()]
current_key_index = 0

def configure_genai():
    global current_key_index
    key = API_KEYS[current_key_index]
    print(f"    [*] Using API Key: {key[:10]}...{key[-5:]}")
    genai.configure(api_key=key)

configure_genai()

generation_config = {
  "temperature": 0.1,
  "top_p": 0.95,
  "top_k": 40,
  "max_output_tokens": 8192,
}

safety_settings = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
]

def is_fully_translated(content):
    """Faýlda rus (kiril) harplarynyň galandygyny barlaýar."""
    russian_chars = re.findall(r'[а-яА-ЯёЁ]', content)
    return len(russian_chars) < 50

def translate_markdown_file(ru_path, tm_path):
    if tm_path.exists():
        with open(tm_path, 'r', encoding='utf-8') as f:
            existing_content = f.read()
            if is_fully_translated(existing_content):
                print(f"    [!] {ru_path.name} is already translated. Skipping...")
                return True

    print(f"\n[+] Processing: {ru_path.name}...")
    with open(ru_path, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')
    chunk_size = 200
    translated_content = []
    
    print(f"    - File size: {len(lines)} lines. Splitting into chunks...")
    
    for i in range(0, len(lines), chunk_size):
        chunk = '\n'.join(lines[i:i+chunk_size])
        if not chunk.strip():
            translated_content.append(chunk)
            continue
            
        print(f"    - Translating: Chunk {i//chunk_size + 1}/{(len(lines)//chunk_size) + 1}")
        
        max_retries = 10
        translated_chunk = None
        for attempt in range(max_retries):
            try:
                time.sleep(5) 
                
                model = genai.GenerativeModel(
                    model_name="models/gemini-flash-lite-latest",
                    generation_config=generation_config,
                    safety_settings=safety_settings,
                    system_instruction=(
                        "Siz professional terjimeçi we harby ekspert. "
                        "Rus dilindäki tehniki/harby tekstleri türkmen diline (LATYN elipbiýinde) örän takyk terjime ediň. "
                        "MÖHÜM: Diňe terjime edilen teksti gaýtaryň. Markdown formatyny üýtgetmäň."
                    )
                )
                
                response = model.generate_content(chunk)
                if response and response.text:
                    res_text = response.text
                    res_text = re.sub(r'!\[(.*?)\]\((.*?)\)', r'![\1](../ru/\2)', res_text)
                    translated_chunk = res_text
                    print(f"    [OK] Chunk translated successfully.")
                    break
                else:
                    print(f"    [!] Empty response, retrying...")
            except Exception as e:
                err = str(e).lower()
                print(f"    [!] Error (Attempt {attempt+1}): {e}")
                
                if "429" in err or "quota" in err:
                    global current_key_index
                    if current_key_index < len(API_KEYS) - 1:
                        current_key_index += 1
                        print(f"    [!] Switching API key... ({current_key_index + 1})")
                        configure_genai()
                    else:
                        print("    [!] All keys hit quota. Waiting 5 minutes...")
                        time.sleep(300) 
                        current_key_index = 0
                        configure_genai()
                else:
                    time.sleep(10)

        if translated_chunk:
            translated_content.append(translated_chunk)
        else:
            print(f"    [X] FATAL: Could not translate chunk in {ru_path.name}")
            return False

    with open(tm_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(translated_content))
    print(f"[OK] Saved: {tm_path.name}")
    return True

def main():
    base_dir = Path(__file__).resolve().parent.parent  # repo köki (tools/-dan ýokarda)
    ru_dir = base_dir / "docs" / "ru"
    tm_dir = base_dir / "docs" / "tm"
    tm_dir.mkdir(parents=True, exist_ok=True)
    
    md_files = [f for f in os.listdir(ru_dir) if f.endswith(".md")]
    md_files.sort()
    
    print(f"Found {len(md_files)} files. Starting translation...")
    
    for filename in md_files:
        ru_path = ru_dir / filename
        tm_path = tm_dir / filename
        success = translate_markdown_file(ru_path, tm_path)
        if not success:
            print(f"    [!] Stopping due to error in {filename}")
            break
            
    print("\n[+] FINISHED!")

if __name__ == "__main__":
    main()
