"""
FK-2000 Bilim Merkezi — Quiz / Synag Motory
=============================================
JSON faýllardan soraglary ýükleýär, random test döredýär,
netijeleri hasaplaýar we ýatda saklaýar.
"""

import json
import random
import time
from pathlib import Path
from datetime import datetime


class QuizEngine:
    """Interaktiw test generatory we netijeleri dolandyryjy."""

    def __init__(self, quizzes_dir: str, results_file: str = None):
        self.quizzes_dir = Path(quizzes_dir)
        self.results_file = Path(results_file) if results_file else self.quizzes_dir.parent / "quiz_results.json"
        self._questions: list[dict] = []
        self._results: list[dict] = []
        self._load_results()

    # ── Soraglary ýüklemek ────────────────────────────────
    def load_questions(self, lang: str = "tm"):
        """Berlen dildäki soraglary JSON faýldan ýükleýär."""
        quiz_file = self.quizzes_dir / f"quiz_{lang}.json"
        if not quiz_file.exists():
            # Eger dil faýly ýok bolsa, islendik bar bolanyny ýükle
            for f in self.quizzes_dir.glob("quiz_*.json"):
                quiz_file = f
                break

        if not quiz_file.exists():
            self._questions = []
            return

        try:
            with open(quiz_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self._questions = data.get("questions", [])
        except Exception as e:
            print(f"Quiz ýüklemek şowsuz: {e}")
            self._questions = []

    def get_sections(self) -> list[str]:
        """Bar bolan bölümleriň sanawyny gaýtarýar."""
        sections = set()
        for q in self._questions:
            if "section" in q:
                sections.add(q["section"])
        return sorted(sections)

    def generate_test(self, count: int = 10, section: str = None) -> list[dict]:
        """Random test döredýär."""
        pool = self._questions.copy()

        if section and section != "all":
            pool = [q for q in pool if q.get("section") == section]

        if not pool:
            return []

        count = min(count, len(pool))
        selected = random.sample(pool, count)

        # Wariantlaryň tertibini garýar
        for q in selected:
            if "options" in q:
                # Dogry jogabyň indeksini tap
                correct_idx = ord(q["answer"].upper()) - ord('A')
                correct_text = q["options"][correct_idx] if correct_idx < len(q["options"]) else ""

                # Garýar
                shuffled = q["options"].copy()
                random.shuffle(shuffled)

                # Täze dogry jogap belgisini tap
                new_idx = shuffled.index(correct_text) if correct_text in shuffled else 0
                q["_shuffled_options"] = shuffled
                q["_correct_idx"] = new_idx
            else:
                q["_shuffled_options"] = q.get("options", [])
                q["_correct_idx"] = 0

        return selected

    # ── Netije hasabaty ───────────────────────────────────
    def calculate_results(self, questions: list[dict], answers: list[int],
                          time_seconds: float) -> dict:
        """Synag netijesini hasaplaýar."""
        total = len(questions)
        correct = 0
        details = []

        for i, q in enumerate(questions):
            user_answer = answers[i] if i < len(answers) else -1
            correct_idx = q.get("_correct_idx", 0)
            is_correct = user_answer == correct_idx

            if is_correct:
                correct += 1

            details.append({
                "question": q.get("question", ""),
                "options": q.get("_shuffled_options", []),
                "user_answer": user_answer,
                "correct_answer": correct_idx,
                "is_correct": is_correct,
                "explanation": q.get("explanation", ""),
                "section": q.get("section", "umumy"),
            })

        score = round((correct / total) * 100) if total > 0 else 0

        result = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "total": total,
            "correct": correct,
            "score": score,
            "time_seconds": round(time_seconds, 1),
            "section": questions[0].get("section", "umumy") if questions else "umumy",
            "details": details,
        }

        # Netijäni ýatda sakla
        self._results.append(result)
        self._save_results()

        return result

    # ── Netijeler statistikasy ────────────────────────────
    def get_stats(self) -> dict:
        """Umumy statistikany gaýtarýar."""
        if not self._results:
            return {
                "total_tests": 0,
                "avg_score": 0,
                "best_score": 0,
                "recent": [],
            }

        scores = [r["score"] for r in self._results]
        return {
            "total_tests": len(self._results),
            "avg_score": round(sum(scores) / len(scores), 1),
            "best_score": max(scores),
            "recent": self._results[-10:][::-1],  # Soňky 10, tersine
        }

    def get_all_results(self) -> list[dict]:
        """Ähli netijeleri gaýtarýar."""
        return self._results[::-1]

    # ── Ýatda saklamak / okamak ───────────────────────────
    def _save_results(self):
        """Netijeleri atomic usulda ýazýar (crash-dan goraýar)."""
        try:
            # details-i saklamak üçin kiçeltmek
            save_data = []
            for r in self._results:
                save_r = {k: v for k, v in r.items() if k != "details"}
                save_data.append(save_r)

            # Atomic write: ilki temp faýla ýaz, soň rename et
            tmp_path = self.results_file.with_suffix('.tmp')
            with open(tmp_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            # Atomic rename (Windows-da os.replace ulan)
            import os
            os.replace(str(tmp_path), str(self.results_file))
        except Exception as e:
            print(f"Netijeleri saklamak şowsuz: {e}")

    def _load_results(self):
        if self.results_file.exists():
            try:
                with open(self.results_file, 'r', encoding='utf-8') as f:
                    self._results = json.load(f)
            except Exception:
                self._results = []
        else:
            self._results = []

    @property
    def question_count(self) -> int:
        return len(self._questions)
