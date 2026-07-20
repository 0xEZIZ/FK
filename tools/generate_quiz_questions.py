import os
import json
import re
from pathlib import Path
import google.generativeai as genai
import envload  # .env-i ýükleýär

# API Key .env / gurşaw üýtgeýjisinden okalýar
API_KEY = os.environ.get("GEMINI_API_KEY", "")
genai.configure(api_key=API_KEY)

# Model configuration
generation_config = {
  "temperature": 0.7,
  "top_p": 0.95,
  "top_k": 40,
  "max_output_tokens": 4092,
}

model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    generation_config=generation_config,
    system_instruction="Siz harby/tehniki tekstlerden test soraglaryny doredyan hunarmen. Berlen tekst esasynda 3-5 sany kop saylawly (A, B, C, D) test soragyny Turkmen dilinde dredin. Jogaplar JSON formatynda bolmaly."
)

def generate_questions_for_file(md_path, section_id):
    print(f"[*] Soraglar doredilyar: {md_path.name} (Bolum: {section_id})...")
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()

    prompt = f"""
Berlen tekstden 3-5 sany test soragyny doredin. 
Bolum ID: {section_id}

Format:
{{
  "questions": [
    {{
      "section": "{section_id}",
      "question": "Sorag tekstini su yere yazyn?",
      "options": ["Wariant A", "Wariant B", "Wariant C", "Wariant D"],
      "answer": "A",
      "explanation": "Dusundiris tekstini su yere yazyn."
    }}
  ]
}}

Tekst:
{content[:8000]}
"""

    try:
        import time
        time.sleep(12) # Rate limit handling
        response = model.generate_content(prompt)
        text = response.text
        # Extract JSON from response
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(0)).get("questions", [])
        return []
    except Exception as e:
        print(f"  [X] Yalnyslyk: {e}")
        return []

def main():
    base_dir = Path(__file__).resolve().parent.parent  # repo köki (tools/-dan ýokarda)
    tm_dir = base_dir / "docs" / "tm"
    quiz_file = base_dir / "quizzes" / "quiz_tm.json"
    
    if not quiz_file.exists():
        existing_data = {"questions": []}
    else:
        with open(quiz_file, 'r', encoding='utf-8') as f:
            existing_data = json.load(f)
    
    existing_questions = existing_data.get("questions", [])
    existing_ids = {q.get("id") for q in existing_questions if "id" in q}
    next_id = max(existing_ids) + 1 if existing_ids else 1
    
    # Section mapping from theme.py
    DOC_FILES = {
        "umumy":       "01_umumy",
        "zrk_prez":    "01b_zrk_prezentasiya",
        "tech_prop":   "01c_tehniki_teklip",
        "sowes":       "02_sowes_mashyny",
        "top":         "03_top_ulgamy",
        "raketa":      "04_raketa",
        "rlsn":        "05_rlsn",
        "rlso":        "06_rlso",
        "ld2":         "07_ld2",
        "dolandyrys":  "08_dolandyrys",
        "aragatnasyk": "09_aragatnasyk",
        "elektrik":    "10_elektrik",
        "oeo":         "11_oeo",
        "mpr":         "12_mpr",
        "zyp":         "13_zyp",
        "tzm":         "14_tzm",
        "ups":         "15_ups",
        "shassi":      "16_shassi",
    }
    
    new_questions = []
    
    for section_id, filename in DOC_FILES.items():
        # Check if section needs questions
        count = sum(1 for q in existing_questions if q.get("section") == section_id)
        if count >= 3:
            continue
            
        md_path = tm_dir / f"{filename}.md"
        if md_path.exists():
            qs = generate_questions_for_file(md_path, section_id)
            for q in qs:
                q["id"] = next_id
                next_id += 1
                new_questions.append(q)

    if new_questions:
        existing_questions.extend(new_questions)
        existing_data["questions"] = existing_questions
        with open(quiz_file, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, ensure_ascii=False, indent=2)
        print(f"\n[OK] {len(new_questions)} sany taze sorag goshuldy!")
    else:
        print("\n[*] Taze sorag goshulmady.")

if __name__ == "__main__":
    main()
