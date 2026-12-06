# Changelog

All notable changes to this project are documented in this file.
Bu projedeki tüm önemli değişiklikler bu dosyada belgelenir.

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) · Versioning: [Semantic Versioning](https://semver.org/)

## [Unreleased]

### Added / Eklendi
- License: GNU General Public License v3.0 (`LICENSE`) / Lisans: GPL-3.0

## [1.0.0] - 2026-12-06

First versioned release. The application existed before without version numbers; this release adds documentation and setup tooling. **The application source code (`*.py`) was not changed.**
İlk sürüm numaralı yayın. Uygulama daha önce sürüm numarası olmadan geliştirildi; bu sürüm dokümantasyon ve kurulum araçları ekler. **Uygulama kaynak kodu (`*.py`) değiştirilmedi.**

### Features in this version / Bu sürümdeki özellikler
- Province/district setup dialog loading 81 provinces and their districts from aygaz.com.tr
- Automatic price checks every 5–120 minutes (default 30) and manual "Check now"
- Automatic location selection on the website before each check
- Product table with images, current price, previous price and change (▲/▼)
- Local price history (last 100 entries per product)
- MSN-style desktop notification pop-up for price changes
- System tray mode with menu (show, check, debug mode, settings, quit)
- Retries (page load ×3, extraction ×5) and a 120-second watchdog
- Debug log tab with statistics, export and automatic debug mode; rotating log file

### Added (repository) / Eklendi (depo)
- `setup.bat` (virtual environment + dependencies) and `run.bat` (launcher using `.venv`)
- `.gitignore` excluding personal data, logs, virtual environments and builds
- Bilingual documentation: README, installation guide, user guide, architecture, troubleshooting
- `SECURITY.md`, `CONTRIBUTING.md`, `ROADMAP.md`, `AGENTS.md`, `CLAUDE.md`, issue templates
- `tools/make_screenshots.py` – documentation screenshots and GIF from the real UI with synthetic data
- `examples/` – synthetic sample config and history files

### Tested / Test edildi
- Clean install with `setup.bat` on Python 3.14.3 (64-bit, Windows 11)
- Full application run on Python 3.11 in a clean virtual environment (336 products recorded)
- Live extraction test against aygaz.com.tr on 2026-12-06: 81 provinces, 25 districts (Ankara), 407 products, 337 with price

### Known issues / Bilinen sorunlar
- Text labels in the notification pop-up are drawn with a thin border (stylesheet inheritance).
- The location can only be changed by deleting `aygaz_config.json`.
