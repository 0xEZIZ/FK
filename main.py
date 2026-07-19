"""
FK-2000 Bilim Merkezi
======================
Esasy giriş nokady.

Programma Executive baş sahypa (pywebview + Microsoft Edge WebView2) bilen açylýar.
WebView2 Runtime HÖKMANY — ol adatça gurnaýjy (installer) tarapyndan awtomatik
gurnalýar. Tapylmasa, programma ulanyja WebView2 gurnamagy maslahat berip ýapylýar
(öňki "klassik Tkinter" ätiýaç interfeýsi aýryldy).
"""
import sys
import os
import traceback

# Ensure app package is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.applog import log as _applog


def _log(msg):
    _applog(f"[main] {msg}")


if __name__ == "__main__":
    _log(f"başlaýar (frozen={getattr(sys, 'frozen', False)})")
    try:
        from app.webview_home import launch
        launch()
    except Exception:
        _log("webview launcher açylmady:\n" + traceback.format_exc())
        raise
