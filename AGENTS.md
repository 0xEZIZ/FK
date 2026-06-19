# FK-2000 Bilim Merkezi — Agent Guide

## Quick start

```bash
python main.py         # launch the desktop app
pyinstaller FK2000.spec  # build dist/FK2000_BilimMerkezi.exe
```

No tests, no lint, no typecheck, no CI.

## Architecture

- **Entrypoint**: `main.py` → `app.main_window.MainWindow.run()` (tkinter)
- **UI**: Tkinter with a military-dark theme (`app/theme.py`). Uses `ttk.Style("clam")` for scrollbars.
- **i18n**: Turkmen (`tm`, default) and Russian (`ru`) — `app/i18n.py`. Language toggled via sidebar; docs reload from `docs/{lang}/`.
- **State persistence**: Quiz results saved atomically to `quiz_results.json` (temp-file + `os.replace`).
- **Frozen detection**: `getattr(sys, 'frozen', False)` + `sys._MEIPASS` used in several places for asset path resolution.

## Key directories

| Path | Purpose |
|---|---|
| `app/` | Main application package (14 modules) |
| `docs/{ru,tm}/` | 16 Markdown docs per language (FK-2000 subsystems) |
| `quizzes/` | `quiz_{lang}.json` — quiz question banks |
| `radargame/` | 3 HTML radar games (opened in browser via `webbrowser.open`) |
| `bluesky-master/`, `boomslang-c2-sim-main/`, `Missile-Command-main/` | Vendored sub-projects (not imported by app; integrated conceptually in V3 simulator) |

## Notable modules

- `app/simulator_v2.py` (1227 lines) — cockpit training simulator with scenario manager
- `app/simulator_v3.py` (2270 lines) — air-defense game with Ashgabat map
- `app/doc_viewer.py` (1127 lines) — custom Markdown renderer (no external viewer, deferred image loading)
- `app/theme.py` — color palette, font loading (GDI32 `AddFontResourceExW`), window dark mode (dwmapi)
- `app/search_engine.py` — full-text search with thread-safe index, Turkmen→Latin normalization

## Security

**API keys are hardcoded** in `chat.js`, `list_models.py`, `generate_quiz_questions.py`, `gemini_translate_docs.py`, and `requirements.txt`. Do not commit or expose these.

## OS quirks

- Dark window title bar via `ctypes.windll.dwmapi.DwmSetWindowAttribute` (Windows 10/11 only)
- Custom fonts (Roboto, Sparon-Demo) loaded via `AddFontResourceExW` with `FR_PRIVATE`
- Files with spaces in names (`main logo.png`, `sidebar logoo.png`, etc.) — match exactly
- Atomic file writes (`quiz_results.json`) use `os.replace` for Windows safety

## Build & distribute

1. `pyinstaller FK2000.spec` → produces `dist/FK2000_BilimMerkezi.exe`
2. Inno Setup script `FK2000_setup.iss` → `Output/FK2000_Setup.exe`
3. The `.spec` includes `app/`, `quizzes/`, `docs/`, `radargame/`, fonts, and image assets as data files
