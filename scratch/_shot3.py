"""Hakyky MainWindow-y gurup HOME ekranyny surata alýar."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tkinter as tk
from app.main_window import MainWindow

app = MainWindow()
r = app.root
r.update_idletasks(); r.update()
r.attributes("-topmost", True); r.update(); time.sleep(0.7); r.update()

try:
    from PIL import ImageGrab
    x, y = r.winfo_rootx(), r.winfo_rooty()
    w, h = r.winfo_width(), r.winfo_height()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app_home.png")
    ImageGrab.grab(bbox=(x, y, x+w, y+h)).save(out)
    print("SAVED", out, w, h)
except Exception as e:
    print("GRAB FAIL", e)
r.destroy()
