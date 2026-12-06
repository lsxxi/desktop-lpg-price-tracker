@echo off
setlocal EnableExtensions EnableDelayedExpansion
chcp 65001 >nul
title LPG Price Tracker - Setup
rem ===========================================================================
rem  One-time setup: creates a virtual environment (.venv) in this folder and
rem  installs the packages from requirements.txt.
rem  Tek seferlik kurulum: bu klasorde sanal ortam (.venv) olusturur ve
rem  requirements.txt icindeki paketleri kurar.
rem ===========================================================================
cd /d "%~dp0"

rem --- Find a 64-bit Python 3.9+ / 64-bit Python 3.9+ bul -------------------
set "CHECK=import sys,struct; sys.exit(0 if sys.version_info>=(3,9) and struct.calcsize('P')==8 else 1)"
set "PY="
for %%V in (3.14 3.13 3.12 3.11 3.10 3.9) do (
    if not defined PY (
        py -%%V -c "!CHECK!" >nul 2>&1 && set "PY=py -%%V"
    )
)
if not defined PY (
    python -c "!CHECK!" >nul 2>&1 && set "PY=python"
)
if not defined PY (
    echo [ERROR] 64-bit Python 3.9 or newer was not found.
    echo [HATA]  64-bit Python 3.9 veya daha yeni bir surum bulunamadi.
    echo         https://www.python.org/downloads/  ^(select "Add python.exe to PATH"^)
    pause
    exit /b 1
)
for /f "delims=" %%I in ('%PY% -c "import sys;print(sys.version.split()[0])"') do set "PYVER=%%I"
echo Python %PYVER% found / bulundu: %PY%

rem --- Create virtual environment / Sanal ortam olustur ----------------------
if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment / Sanal ortam olusturuluyor: .venv
    %PY% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Could not create .venv / .venv olusturulamadi.
        pause
        exit /b 1
    )
)

rem --- Install packages / Paketleri kur --------------------------------------
echo Installing packages / Paketler kuruluyor (PyQt5, PyQtWebEngine, requests)...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Package installation failed. Check your internet connection.
    echo [HATA]  Paket kurulumu basarisiz. Internet baglantinizi kontrol edin.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" -c "import PyQt5.QtWebEngineWidgets, requests" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Packages installed but cannot be imported. See docs\TROUBLESHOOTING.md
    pause
    exit /b 1
)

echo.
echo Setup complete. Start the app with run.bat
echo Kurulum tamamlandi. Uygulamayi run.bat ile baslatin.
if /i not "%~1"=="/quiet" pause
exit /b 0
