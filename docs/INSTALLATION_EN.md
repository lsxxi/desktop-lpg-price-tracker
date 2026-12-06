# Installation Guide

> Türkçe: [INSTALLATION_TR.md](INSTALLATION_TR.md)

## 1. Requirements

| Item | Requirement |
|---|---|
| OS | Windows 10 / 11, 64-bit |
| Python | 3.9 or newer, **64-bit** (tested: 3.11.x and 3.14.x) |
| Disk | ~300 MB for `.venv` |
| Network | Internet access to `pypi.org` (install) and `www.aygaz.com.tr` (runtime) |

> 32-bit Python is **not** supported: PyQtWebEngine has no 32-bit Windows packages. `setup.bat` skips 32-bit installations automatically.

## 2. Install Python

1. Download the 64-bit installer from <https://www.python.org/downloads/windows/>.
2. In the installer tick **"Add python.exe to PATH"**, then **Install Now**.
3. Check in PowerShell:
   ```powershell
   py -0p
   ```
   At least one entry must be 3.9+ and not end with `-32`.

## 3. Get the code

**ZIP:** on the repository page click **Code → Download ZIP**, then extract it, for example to `C:\Apps\lpg-price-tracker`.

**Git:**
```powershell
git clone https://github.com/lsxxi/desktop-lpg-price-tracker.git
cd desktop-lpg-price-tracker
```

## 4a. Automatic setup (recommended)

Double-click **`setup.bat`**, or run:

```powershell
.\setup.bat
```

It will:
1. find a 64-bit Python 3.9+ (tries `py -3.14` … `py -3.9`, then `python`),
2. create a virtual environment in `.venv`,
3. install `PyQt5`, `PyQtWebEngine` and `requests` from `requirements.txt`,
4. verify that the packages can be imported.

`setup.bat` can be run again at any time; it reuses the existing `.venv`.

## 4b. Manual setup

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 5. Start

| Method | Notes |
|---|---|
| `run.bat` | Recommended. Uses `.venv`, no console window. Runs `setup.bat` on first use. |
| `.\.venv\Scripts\python.exe main.py` | With console output (useful for debugging). |
| `Aygaz_Baslat.bat` | Original launcher. Uses the **system** Python and installs missing packages into it. |

## 6. Optional: start with Windows

The app has no built-in autostart. To add it manually:
1. Press `Win + R`, type `shell:startup`, press Enter.
2. Right-click → **New → Shortcut**, target: the full path of `run.bat`.

## 7. Update

Replace the program files with the new version (or `git pull`) and run `setup.bat` again.
Your files `aygaz_config.json` and `aygaz_price_history.json` are kept.

## 8. Uninstall

Quit the app from the tray menu (**Çıkış**) and delete the folder. The app writes nothing outside its own folder and makes no registry entries.
