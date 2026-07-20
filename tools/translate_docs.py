import os
from pathlib import Path
from deep_translator import GoogleTranslator
import time

def translate_markdown():
    base_dir = Path(__file__).resolve().parent.parent  # repo köki (tools/-dan ýokarda)
    ru_dir = base_dir / "docs" / "ru"
    tm_dir = base_dir / "docs" / "tm"
    
    tm_dir.mkdir(parents=True, exist_ok=True)
    
    # Symlink images dir from ru to tm, or copy it
    # We will just write a relative path in markdown, it points to docs/ru/images
    
    translator = GoogleTranslator(source='ru', target='tk')
    
    for filename in os.listdir(ru_dir):
        if not filename.endswith(".md"):
            continue
            
        ru_path = ru_dir / filename
        tm_path = tm_dir / filename
        
        # Skip if already translated
        if tm_path.exists():
            continue
            
        print(f"Processing: {filename}", flush=True)
        
        full_translation = filename in ("01_umumy.md", "01b_zrk_prezentasiya.md")
        
        with open(ru_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        translated_lines = []
        for line in lines:
            line_stripped = line.strip()
            
            # Keep empty lines
            if not line_stripped:
                translated_lines.append("\n")
                continue
                
            # Keep image tags, but fix the path to point to the ru images dir
            if line_stripped.startswith("!["):
                import re
                line = re.sub(r'!\[(.*?)\]\((.*?)\)', r'![\1](../ru/\2)', line)
                translated_lines.append(line)
                continue
                
            # Keep separators
            if line_stripped in ('---', '***', '___'):
                translated_lines.append(line)
                continue
                
            # Parse headings
            prefix = ""
            text_to_translate = line_stripped
            
            if text_to_translate.startswith("#"):
                parts = text_to_translate.split(" ", 1)
                if len(parts) == 2:
                    prefix = parts[0] + " "
                    text_to_translate = parts[1]
                else:
                    text_to_translate = ""
                    
            elif text_to_translate.startswith("- "):
                prefix = "- "
                text_to_translate = text_to_translate[2:]
                
            # Tables
            if "|" in text_to_translate and text_to_translate.startswith("|"):
                cells = [c.strip() for c in text_to_translate.split("|")[1:-1]]
                # check if separator row
                if all(c.replace("-", "").strip() == "" for c in cells):
                    translated_lines.append(line)
                    continue
                
                translated_cells = []
                for cell in cells:
                    if cell:
                        try:
                            translated_cells.append(translator.translate(cell))
                            time.sleep(0.1)
                        except Exception as e:
                            print(f"Error translating cell '{cell}': {e}")
                            translated_cells.append(cell)
                    else:
                        translated_cells.append("")
                        
                translated_lines.append("| " + " | ".join(translated_cells) + " |\n")
                continue
                
            if text_to_translate:
                if full_translation or text_to_translate.startswith("#") or prefix == "- ":
                    try:
                        translated_text = translator.translate(text_to_translate)
                        translated_lines.append(f"{prefix}{translated_text}\n")
                        time.sleep(0.05) # to prevent rate limiting
                    except Exception as e:
                        print(f"Error translating line '{text_to_translate}': {e}")
                        translated_lines.append(line)
                else:
                    # Skip translation for large paragraphs to save time
                    translated_lines.append(f"{prefix}{text_to_translate}\n")
            else:
                translated_lines.append(line)
                
        with open(tm_path, 'w', encoding='utf-8') as f:
            f.writelines(translated_lines)
            
        print(f"✅ Translated: {filename}")
        
if __name__ == '__main__':
    translate_markdown()
