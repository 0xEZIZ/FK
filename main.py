"""
FK-2000 Bilim Merkezi
======================
Esasy giriş nokady.
"""
import sys
import os

# Ensure app package is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.main_window import MainWindow

if __name__ == "__main__":
    app = MainWindow()
    app.run()
