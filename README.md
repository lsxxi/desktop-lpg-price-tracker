<p align="center">
  <img src="docs/images/banner/banner.svg" alt="LPG Price Tracker – unofficial Windows desktop app for LPG cylinder prices on aygaz.com.tr" width="100%">
</p>

<p align="center">
  <b>English</b> · <a href="README_TR.md">Türkçe</a>
</p>

<h1 align="center">LPG Price Tracker (Tüp Gaz Fiyat İzleyici)</h1>

<p align="center">
  A Windows desktop app that watches LPG cylinder prices published on <b>aygaz.com.tr</b> for your province and district,<br>
  keeps a local price history and shows a desktop notification when a price changes.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/PyQt5-5.15-41CD52?style=flat-square&logo=qt&logoColor=white" alt="PyQt5 5.15">
  <img src="https://img.shields.io/badge/QtWebEngine-5.15-41CD52?style=flat-square&logo=qt&logoColor=white" alt="QtWebEngine 5.15">
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D4?style=flat-square&logo=windows&logoColor=white" alt="Windows 10/11">
  <img src="https://img.shields.io/badge/Version-1.0.0-informational?style=flat-square" alt="Version 1.0.0">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-GPL--3.0-blue?style=flat-square" alt="License: GPL-3.0"></a>
</p>

> [!IMPORTANT]
> **Unofficial project.** This software is **not** made, endorsed or supported by Aygaz A.Ş. "Aygaz" is a trademark of its owner and is used here only to describe which public website the app reads. Prices shown by the app are copied from the public website and may be delayed or wrong; always confirm prices with your dealer.
>
> **For personal, non-commercial use only.** Product names, prices and images on the website belong to Aygaz A.Ş. and are not covered by this project's license.

---

## 📑 Contents

- [Purpose](#-purpose) · [Problems it solves](#-problems-it-solves) · [Features](#-features) · [Screenshots](#️-screenshots)
- [System requirements](#-system-requirements) · [Installation](#-installation) · [Quick start](#-quick-start) · [Usage examples](#-usage-examples)
- [Technologies](#️-technologies) · [Architecture](#️-architecture) · [Project structure](#-project-structure)
- [Troubleshooting](#-troubleshooting) · [Known limitations](#️-known-limitations) · [Roadmap](#️-roadmap)
- [Contributing](#-contributing) · [License](#️-license-and-copyright) · [Developer](#-developer)

## 🎯 Purpose

LPG cylinder (tüp gaz) prices in Turkey depend on the province and district, and they change from time to time. The official website only shows the price for the location you select, and it does not notify you when the price changes.

**LPG Price Tracker** checks the public product page `aygaz.com.tr/urunler` in the background at a fixed interval, reads the prices for your saved location, and tells you when something changes.

## 🧩 Problems it solves

| Problem | How the app helps |
|---|---|
| Prices differ by province/district | The app selects **your** province and district on the site before reading prices |
| You have to check the website by hand | Automatic check every **5–120 minutes** (default 30) |
| You miss price changes | **Desktop notification** with old and new price and the difference |
| No record of past prices | **Local price history**, up to 100 entries per product |
| A browser tab must stay open | Runs quietly in the **system tray** |

## ✨ Features

**Location**
- First-start setup dialog that loads the **81 provinces** and the districts of the selected province directly from the website.
- Before every check, the app makes sure the saved location is selected on the site (it automates the site's own location form).

**Price monitoring**
- Reads all products on the products page: name, current price, previous (list) price and image.
- Automatic checks on a timer, plus a **"Check now"** button (window and tray menu).
- Compares each price with the last recorded one and marks changes with ▲ (increase) or ▼ (decrease).

**Notifications and tray**
- Pop-up notification in the bottom-right corner: shows products one by one every 5 s, closes itself after 30 s, pauses while the mouse is over it.
- After the first successful check the window goes to the tray and a summary pop-up appears.
- Tray menu: Show · Check now · Debug mode · Settings · Quit. Closing the window keeps the app running in the tray.

**Data and reliability**
- Price history saved to `aygaz_price_history.json` (last 100 entries per product); the history tab shows the last 5 per product.
- Retries: page load up to 3 times, product reading up to 5 times; a 120-second watchdog ends a stuck check.
- Product images are downloaded in the background and cached, so the window does not freeze.

**Diagnostics**
- Built-in **Debug Log** tab: last 500 entries in memory, error/warning counters, clear and **export to .txt**.
- Debug mode switches on automatically after 3 consecutive errors.
- Warnings and errors are written to `aygaz_debug.log` (rotated at 10 MB, 3 files kept).

> The interface of the app is in **Turkish**.

## 🖼️ Screenshots

> All screenshots show the real application windows filled with **synthetic demo data** (fictional products and prices, sample location Ankara / Çankaya). They were generated with [`tools/make_screenshots.py`](tools/make_screenshots.py).

<p align="center">
  <img src="docs/images/screenshots/demo.gif" alt="Animated tour: setup, products, price history, settings and notification pop-up" width="720">
</p>

| Products and price changes | Price history |
|---|---|
| <img src="docs/images/screenshots/02-main-products.png" alt="Main window with product table and price changes" width="420"> | <img src="docs/images/screenshots/03-price-history.png" alt="Price history tab" width="420"> |
| **First-start location setup** | **Settings** |
| <img src="docs/images/screenshots/01-setup-location.png" alt="Province and district selection dialog" width="320"> | <img src="docs/images/screenshots/05-settings.png" alt="Settings dialog with check interval" width="300"> |
| **Price change notification** | **Debug log** |
| <img src="docs/images/screenshots/06-notification-popup-1.png" alt="Desktop notification pop-up" width="320"> | <img src="docs/images/screenshots/04-debug-log.png" alt="Debug log tab" width="420"> |

## 💻 System requirements

| Item | Requirement |
|---|---|
| Operating system | Windows 10 or 11, **64-bit** (other systems not tested) |
| Python | **3.9 or newer, 64-bit** — tested with **3.11** and **3.14** |
| Disk space | about 300 MB for the virtual environment (Qt + Chromium engine; measured 289 MB) |
| Internet | needed for installation and for every price check |

## 📦 Installation

**Easiest way (Windows):**

1. Install 64-bit Python from [python.org](https://www.python.org/downloads/) and tick **"Add python.exe to PATH"**.
2. Download this repository (**Code → Download ZIP**) and extract it, or clone it:
   ```powershell
   git clone https://github.com/lsxxi/desktop-lpg-price-tracker.git
   ```
3. Double-click **`setup.bat`**. It creates a virtual environment in `.venv` and installs the packages (about 110 MB download).

**Manual installation:**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Full guide: [docs/INSTALLATION_EN.md](docs/INSTALLATION_EN.md)

## 🚀 Quick start

1. Double-click **`run.bat`** (it runs `setup.bat` automatically the first time).
2. In the setup dialog, choose your **province** and **district**, set the check interval and click **Kaydet ve Başla** (Save and start).
3. The first check takes about 30–60 seconds. Afterwards the window moves to the system tray and a notification shows the current prices.
4. Double-click the tray icon to open the window again.

## 🧭 Usage examples

| I want to… | Do this |
|---|---|
| check prices right now | Tray icon → **Şimdi Kontrol Et** (Check now) |
| check less often | Tray icon → **Ayarlar** (Settings) → change the interval (5–120 min) |
| change my location | Quit the app, delete `aygaz_config.json`, start again → setup dialog opens |
| see older prices | Open the window → **Fiyat Geçmişi** (Price history) tab |
| report a problem | **Debug Log** tab → **Export**, attach the `.txt` file to an issue |
| start without a console window | use `run.bat` (or the original `Aygaz_Baslat.bat`, which uses the system Python) |

Step-by-step guide: [docs/USER_GUIDE_EN.md](docs/USER_GUIDE_EN.md)

## 🛠️ Technologies

| Technology | Used for | License |
|---|---|---|
| [Python](https://www.python.org/) 3.9+ | application language | PSF |
| [PyQt5](https://www.riverbankcomputing.com/software/pyqt/) 5.15 | desktop UI, tray, timers, networking | **GPL v3** / commercial |
| [PyQtWebEngine](https://www.riverbankcomputing.com/software/pyqtwebengine/) 5.15 | hidden Chromium browser that renders the website | **GPL v3** / commercial |
| Qt 5.15 (PyQt5-Qt5, PyQtWebEngine-Qt5 wheels) | runtime libraries | LGPL v3 |
| [requests](https://requests.readthedocs.io/) | image download helper | Apache-2.0 |
| JavaScript (injected) | location selection and price extraction inside the page | — |

## 🏗️ Architecture

```mermaid
flowchart LR
    U([User]) -->|first start| SD[SetupDialog]
    SD -->|save| CFG[(aygaz_config.json)]
    MW[MainWindow] -->|every N min| WV[Hidden QWebEngineView]
    WV -->|loads| SITE[(aygaz.com.tr/urunler)]
    WV -->|runs JS from| PR[parser.py]
    MW --> PH[(aygaz_price_history.json)]
    MW --> POP[Notification pop-up]
    MW --> TRAY[System tray]
    MW --> LOG[DebugLogger] --> LF[(aygaz_debug.log)]
```

A check runs in these steps: **load page → verify/select location → reload → scroll (lazy images) → extract products → compare with history → update table, history and notification.**
Details, module responsibilities and data formats: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## 📁 Project structure

```
desktop-lpg-price-tracker/
├── main.py                 # entry point, MainWindow, check workflow, tray
├── dialogs.py              # SetupDialog (location) and SettingsDialog (interval)
├── parser.py               # JavaScript: polyfills, location form automation, product extraction
├── webtasks.py             # run_async_js – runs async JS in QtWebEngine and polls the result
├── popup.py                # MSNPopupWidget – desktop notification
├── utils.py                # async image loader, price parsing/formatting
├── config.py               # constants, config and history file handling
├── debug.py                # DebugLogger, error statistics, log file rotation
├── requirements.txt        # runtime dependencies
├── setup.bat / run.bat     # Windows setup (venv) and launcher
├── Aygaz_Baslat.bat        # original launcher (system Python)
├── examples/               # synthetic sample config and history files
├── tools/                  # make_screenshots.py (documentation images)
└── docs/                   # guides, architecture, images
```

Files created at runtime and **never** committed: `aygaz_config.json`, `aygaz_price_history.json`, `aygaz_debug.log`.

## 🩺 Troubleshooting

| Symptom | Likely cause → fix |
|---|---|
| `setup.bat`: "64-bit Python 3.9 or newer was not found" | Install 64-bit Python and tick "Add to PATH" |
| "Sayfa yüklenemedi" (page could not be loaded) | No internet or the site is down → wait for the next check |
| "İl listesi alınamadı" / no products found | The website layout probably changed → open an issue with the exported debug log |
| Prices are shown for the wrong location | Delete `aygaz_config.json` and run setup again |
| The window disappeared | It is in the system tray (check the hidden icons ^) |

More: [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)

## ⚠️ Known limitations

- Works by reading the website's HTML. **If aygaz.com.tr changes its page layout, price reading can stop working** until the code is updated.
- One location at a time; the location can only be changed by deleting `aygaz_config.json`.
- No search, filter, chart or report screens; the price history is shown as text and cannot be exported from the UI.
- User interface is Turkish only. Tested on Windows only.
- Price history is keyed by product name; a renamed product starts a new history.
- No automated test suite yet.
- Minor visual issue: text labels inside the notification pop-up are drawn with a thin border.

## 🗺️ Roadmap

Planned ideas (not implemented yet): change location from the Settings dialog, price charts, CSV export, English UI, optional start with Windows, automated tests. See [ROADMAP.md](ROADMAP.md).

## 🤝 Contributing

Bug reports and suggestions are welcome through **Issues**. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first. Never attach your `aygaz_config.json` or personal data.
AI coding agents should start with [AGENTS.md](AGENTS.md).

## ⚖️ License and copyright

© 2026 Mustafa KIROĞLU. This project is licensed under the **GNU General Public License v3.0** – see [LICENSE](LICENSE).
You may use, study, change and share it; if you distribute a modified version, it must also be released under GPL-3.0 with its source code.
GPL-3.0 was chosen because the app is built on **PyQt5 / PyQtWebEngine, which are GPL v3** themselves.

"Aygaz" is a trademark of its respective owner. This project is independent and unofficial. Product names, prices and images belong to Aygaz A.Ş.; the website's legal notice allows personal copies but forbids commercial use. The app only reads them from the public website for **personal, non-commercial** price monitoring and stores them on your own computer; this repository contains none of that content (screenshots use synthetic data and placeholder images). The GPL-3.0 license covers this project's code only, not the website's content.

Security: see [SECURITY.md](SECURITY.md).

## 👤 Developer

**Mustafa KIROĞLU** · GitHub [@lsxxi](https://github.com/lsxxi)
