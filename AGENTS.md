# FK-2000 Bilim Merkezi — Agent Guide

## Quick start

```bash
python main.py           # launch the desktop app (requires Edge WebView2 Runtime)
pyinstaller FK2000.spec  # build dist/FK2000_BilimMerkezi.exe
```

No tests, no lint, no typecheck, no CI. **WebView2 Runtime is required** — the installer (`FK2000-installer.iss`) bundles and silently installs it (`vendor\MicrosoftEdgeWebView2RuntimeInstallerX64.exe`) when absent.

## Architecture

- **Entrypoint**: `main.py` → `app.webview_home.launch()` — a pywebview + Microsoft Edge WebView2 (Chromium) HTML/CSS/JS home page. **WebView2 is required**; if missing the app shows a message and exits (the old classic Tkinter fallback was removed).
- **UI**: `app/web/home.html` rendered in WebView2. Docs / quiz / dashboard / about are rendered *inline* in the home page via the JS↔Python bridge (`Api` in `webview_home.py`). Interactive modules (3D sim, cabin, displays, toggle panels, `boevoy`, `upravleniye`) open in a **new webview window** (`_open_html`). Routing tables live in `app/theme.py` (`NAV_SECTIONS`, `DOC_FILES`, `HTML_APPS`, `RADAR_FILES`).
- **i18n**: Turkmen (`tm`, default), Russian (`ru`), partial English — `app/i18n.py` + JS labels.
- **State persistence**: Quiz results saved atomically to `quiz_results.json` (temp-file + `os.replace`); frozen builds write to `%LOCALAPPDATA%\FK2000_BilimMerkezi\`.
- **Frozen detection**: `getattr(sys, 'frozen', False)` + `sys._MEIPASS` used for asset path resolution.
- **Static server**: `webview_home.py` spins up a localhost HTTP server so ES-module HTML modules load (file:// blocks module imports under CORS).

## Key directories

| Path | Purpose |
|---|---|
| `app/` | Main application package (webview_home, theme, i18n, quiz_engine, search_engine, ...) |
| `docs/{ru,tm}/` | Markdown docs per language (FK-2000 subsystems) |
| `quizzes/` | `quiz_{lang}.json` — quiz question banks |
| `radargame/`, `FARR/`, `fire_zone/`, `tumbler/`, `kabinaa/` | HTML interactive modules + assets referenced by `HTML_APPS`/`RADAR_FILES` |
| `tools/` | Dev/build scripts (translation, quiz-gen, icon convert, tests, AV-exclusion) — anchor paths to repo root via `Path(__file__).parent.parent` |
| `_source/` | Raw source materials NOT used at runtime: `images/`, `documents/` (pptx/docx), `text/`, `audio/` |
| `logs/` | Runtime/build logs (git-ignored) |
| `_archive/` | Superseded files (old installer/spec, backups) |
| `_experiments/` | Unused/vendored sub-projects (skk, bluesky, boomslang, Missile-Command, ...) — not imported by app |

Root holds only: `main.py`, config (`.env*`, `requirements.txt`, `package.json`), build (`FK2000.spec`, `FK2000-installer.iss`), project docs (`README.md`, `AGENTS.md`, ...), and the runtime assets/HTML modules that `HTML_APPS`/`FK2000.spec` reference by root-relative path.

## Notable modules (after classic-Tkinter removal)

- `app/webview_home.py` (~680 lines) — pywebview launcher + JS↔Python `Api` bridge (docs/quiz/dashboard/about/search inline; HTML modules in child windows). WebView2 detection, GPU flags, bundled-runtime support, localhost static server.
- `app/search_engine.py` — bilingual offline search / local RAG: thread-safe index, Turkmen morphological (prefix) matching, IDF weighting, RU→TM synonym bridge, intent detection.
- `app/theme.py` — color palette, font loading (GDI32 `AddFontResourceExW`), window dark mode (dwmapi), **routing tables** (`NAV_SECTIONS`, `DOC_FILES`, `HTML_APPS`, `RADAR_FILES`).
- `app/quiz_engine.py` — quiz generation, option shuffling, atomic results persistence.
- `app/ai_assistant.py` — *unused* cloud (Gemini) RAG helper, kept for reference.

The interactive simulators/panels are now HTML (Three.js/React) modules referenced from `HTML_APPS`, not Python. The former Tkinter modules (`main_window`, `sidebar`, `doc_viewer`, `simulator_v2/v3`, `scenario*`, `skk_panel`, `boevoy_mashyn_panel`, `upravleniye_panel`, `cabin_panorama`, `dashboard`, `about_dialog`, `ui`) were removed.

## Security

**API keys live in `.env`** (git-ignored, never committed) and are read at runtime by `chat.js`, `list_models.py`, `generate_quiz_questions.py`, `gemini_translate_docs.py`. The `.env` in the working tree holds **real, live** Gemini + DeepSeek keys — rotate them if exposed. The app itself (webview home) needs no keys; only the dev/translation scripts do.

## OS quirks

- Dark window title bar via `ctypes.windll.dwmapi.DwmSetWindowAttribute` (Windows 10/11 only)
- Custom fonts (Roboto, Sparon-Demo) loaded via `AddFontResourceExW` with `FR_PRIVATE`
- Files with spaces in names (`main logo.png`, `sidebar logoo.png`, etc.) — match exactly
- Atomic file writes (`quiz_results.json`) use `os.replace` for Windows safety

## Build & distribute

1. `pyinstaller FK2000.spec` → produces `dist/FK2000_BilimMerkezi.exe`
2. Inno Setup script `FK2000-installer.iss` → `installer_output/FK2000-BilimMerkezi-Setup.exe`. It silently installs the bundled WebView2 Runtime (`vendor\...InstallerX64.exe`) when `IsWebView2Installed` is false.
3. The `.spec` includes `app/`, `quizzes/`, `docs/`, `radargame/`, the HTML modules, fonts, and image assets as data files.
