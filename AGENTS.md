# AGENTS.md

Instructions for AI coding agents (Codex, Claude Code, DeepSeek and others) and human contributors.
This file is the **single source of truth** for project rules. `CLAUDE.md` imports it.

## Project overview
- **What it is:** Windows desktop app (PyQt5) that monitors LPG cylinder prices on the public page aygaz.com.tr/urunler for a saved province/district, keeps a local price history and shows tray notifications on price changes. **Unofficial** – not affiliated with Aygaz A.Ş.
- **Category:** `cat-desktop` (see lsxxi/project-catalog CATEGORIES.md)
- **Main technologies:** Python 3.9+ (tested 3.11, 3.14), PyQt5 5.15, PyQtWebEngine 5.15 (Chromium 83), requests, injected JavaScript
- **Status:** v1.0.0, working; UI is Turkish

## Commands
```powershell
# setup (creates .venv and installs requirements)
.\setup.bat
# run without console
.\run.bat
# run with console output (debugging)
.\.venv\Scripts\python.exe main.py
# regenerate documentation screenshots/GIF (synthetic data, no network)
.\.venv\Scripts\python.exe -m pip install -r tools\requirements-dev.txt
.\.venv\Scripts\python.exe tools\make_screenshots.py
# tests: no automated test suite yet – see "Testing"
```

## Project structure
| Path | Contents |
|---|---|
| `main.py` | entry point, `MainWindow`, check workflow, tray |
| `dialogs.py` | `SetupDialog`, `SettingsDialog` |
| `parser.py` | JavaScript strings (polyfill, location automation, extraction) |
| `webtasks.py` | `run_async_js` (poll async JS results) |
| `popup.py` | `MSNPopupWidget` notification |
| `utils.py` | async image loader, `parse_price`, `format_price` |
| `config.py` | constants, JSON load/save |
| `debug.py` | `DebugLogger` |
| `docs/` | user/installation guides (EN+TR), architecture, troubleshooting, images |
| `tools/` | documentation tooling only |
| `examples/` | synthetic sample data |

## Code style
- Python: PEP 8-ish, 4 spaces. Identifiers in English; **UI strings and comments are Turkish** – keep that consistent.
- JavaScript in `parser.py` must run on **Chromium 83** (QtWebEngine 5.15.2): avoid features newer than ES2020 unless polyfilled in `POLYFILL_JS`. Remember to escape backslashes inside Python strings.
- Async page work goes through `webtasks.run_async_js`; never block the Qt event loop (no `time.sleep`, no synchronous network in the UI thread).
- Keep the docs in both languages in sync (README.md ↔ README_TR.md, docs/*_EN ↔ *_TR).

## Rules (all agents)
1. Never commit secrets, `.env`, `aygaz_config.json`, `aygaz_price_history.json`, logs, `.venv`, builds or personal data.
2. Never force push, rewrite history, delete/rename the repository or change its visibility.
3. Do not enable paid services or add paid dependencies.
4. The project is GPL-3.0 (`LICENSE`). Do not change the license; only add dependencies whose licenses are GPL-3.0 compatible.
5. Do not add Aygaz logos/brand images; keep the "unofficial" disclaimers.
6. Stay within the task; do not refactor unrelated code. Ask before large structural changes.
7. Test before finishing (see below) and report failures honestly; never invent test results.
8. Add a line to `CHANGELOG.md` under `[Unreleased]`.
9. Keep requests to the website moderate: do not lower the 5-minute minimum interval.

## Testing
Manual checklist (until automated tests exist):
1. Delete/rename `aygaz_config.json` in a **test copy** → setup dialog loads provinces and districts.
2. Save → first check completes, status shows product count, window hides to tray, pop-up appears.
3. **Şimdi Kontrol Et** works; no overlapping checks.
4. Settings dialog saves the interval.
5. Debug Log tab: export creates a `.txt`.
Use a neutral test location (e.g. Ankara / Çankaya), never real user data in commits or screenshots.

## Current work (hand-off notes)
<!-- An agent that stops mid-task writes here: date, agent, what is done, what is left. Remove when finished. -->
- _none_

## Notes / gotchas
- The site is client-rendered (Next.js) with react-select location form; CSS class names used: `.location-selector`, `.dropdown.location form`, `.select__control`, `.select__option`, `[class*="price-new"]`, `[class*="price-old"]`, links containing `-pid-`. Site changes break extraction first.
- `loadFinished` can fire several times (redirects, reload after saving location) – guarded by `_page_handled`.
- Prices use Turkish format (`1.090,50 TL`); use `utils.parse_price` / `format_price`.
- `DebugLogger` is a singleton; it writes WARNING+ to `aygaz_debug.log` next to the code.
