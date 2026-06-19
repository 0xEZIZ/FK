import tkinter as tk
from tkinter import font
import os
import ctypes
import sys

def load_fonts():
    try:
        base_path = os.getcwd() 
        sparon_path = os.path.join(base_path, "Sparon-Demo.otf")
        FR_PRIVATE = 0x10
        if os.path.exists(sparon_path):
            ctypes.windll.gdi32.AddFontResourceExW(sparon_path, FR_PRIVATE, 0)
    except Exception:
        pass

root = tk.Tk()
load_fonts()
families = font.families()
with open("font_families.txt", "w", encoding="utf-8") as f:
    for fam in sorted(families):
        try:
            f.write(fam + "\n")
        except:
            pass
root.destroy()
