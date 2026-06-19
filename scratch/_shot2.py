"""Hakyky Sidebar + Dashboard-y app shell ýaly gurup surata alýar."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tkinter as tk
from app.theme import COLORS, load_fonts, apply_window_theme
from app.sidebar import Sidebar
from app.dashboard import Dashboard

load_fonts()


class MockQuiz:
    def get_stats(self):
        return {
            "total_tests": 12, "avg_score": 74, "best_score": 92,
            "recent": [
                {"date": "2026-06-18", "section": "Top ulgamy",   "total": 10, "correct": 9, "score": 90, "time_seconds": 184},
                {"date": "2026-06-17", "section": "Radar (РЛСН)",  "total": 10, "correct": 7, "score": 70, "time_seconds": 240},
                {"date": "2026-06-15", "section": "Raketa ulgamy", "total": 10, "correct": 5, "score": 50, "time_seconds": 301},
                {"date": "2026-06-14", "section": "Söweş maşyny",  "total": 10, "correct": 9, "score": 92, "time_seconds": 156},
                {"date": "2026-06-12", "section": "OEO ulgamy",    "total": 10, "correct": 8, "score": 80, "time_seconds": 210},
            ],
        }


root = tk.Tk()
root.title("FK-2000 — premium shell")
root.geometry("1500x820+20+20")
root.configure(bg=COLORS["bg_primary"])
try:
    apply_window_theme(root)
except Exception:
    pass

main = tk.Frame(root, bg=COLORS["bg_primary"])
main.pack(fill=tk.BOTH, expand=True)

sb = Sidebar(main)
sb.pack(side=tk.LEFT, fill=tk.Y)
sb.set_active("dashboard")
tk.Frame(main, bg=COLORS["border"], width=1).pack(side=tk.LEFT, fill=tk.Y)

content = tk.Frame(main, bg=COLORS["bg_primary"])
content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
Dashboard(content, MockQuiz(), "tm").pack(fill=tk.BOTH, expand=True)

root.update_idletasks(); root.update()
root.lift(); root.attributes("-topmost", True); root.update(); time.sleep(0.5); root.update()

try:
    from PIL import ImageGrab
    x, y = root.winfo_rootx(), root.winfo_rooty()
    w, h = root.winfo_width(), root.winfo_height()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app_premium.png")
    ImageGrab.grab(bbox=(x, y, x+w, y+h)).save(out)
    print("SAVED", out)
except Exception as e:
    print("GRAB FAIL", e)
root.destroy()
