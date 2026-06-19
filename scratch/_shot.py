"""Prototipi gurup, ekran suratyny PNG-e ýazýar (mainloop-syz)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tkinter as tk
import dashboard_prototype as dp

root = tk.Tk()
root.title("shot")
root.geometry("1340x760+40+40")
root.configure(bg="#000000")

top = tk.Frame(root, bg="#000000"); top.pack(fill=tk.X, pady=(10,0))
tk.Label(top, text="ÖŇ — häzirki", font=(dp.F,13,"bold"), fg="#888", bg="#000000").pack(side=tk.LEFT, expand=True)
tk.Label(top, text="SOŇ — premium", font=(dp.F,13,"bold"), fg=dp.NEW["accent"], bg="#000000").pack(side=tk.LEFT, expand=True)
body = tk.Frame(root, bg="#000000"); body.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
dp.build_before(body).pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
tk.Frame(body, bg="#2A2D32", width=2).pack(side=tk.LEFT, fill=tk.Y)
dp.build_after(body).pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

root.update_idletasks(); root.update()
root.lift(); root.attributes("-topmost", True); root.update(); time.sleep(0.4); root.update()

try:
    from PIL import ImageGrab
    x, y = root.winfo_rootx(), root.winfo_rooty()
    w, h = root.winfo_width(), root.winfo_height()
    img = ImageGrab.grab(bbox=(x, y, x+w, y+h))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dashboard_compare.png")
    img.save(out)
    print("SAVED", out)
except Exception as e:
    print("GRAB FAIL", e)
root.destroy()
