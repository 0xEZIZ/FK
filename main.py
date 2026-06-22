"""
FK-2000 Bilim Merkezi
======================
Esasy giriş nokady.

  • Argumentsiz       → täze Executive baş sahypa (pywebview launcher).
  • --section <id>    → klassik Tkinter programma şol bölümde açylýar.
  • --classic         → klassik Tkinter programma (baş sahypadan).
"""
import sys
import os
import argparse

# Ensure app package is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--section", default=None)
    parser.add_argument("--classic", action="store_true")
    args, _ = parser.parse_known_args()

    if args.section or args.classic:
        # Klassik Tkinter interfeýs (bölüm mazmuny)
        from app.main_window import MainWindow
        app = MainWindow(start_section=args.section)
        app.run()
    else:
        # Täze pywebview baş sahypa (launcher)
        try:
            from app.webview_home import launch
            launch()
        except Exception as e:
            print(f"[main] webview launcher açylmady ({e}), klassik interfeýse geçilýär.")
            from app.main_window import MainWindow
            app = MainWindow()
            app.run()
