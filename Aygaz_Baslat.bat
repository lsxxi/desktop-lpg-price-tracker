@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Tup Gaz Fiyat Izleyici
rem ===========================================================================
rem  Tup Gaz Fiyat Izleyici - Baslatici (resmi Aygaz uygulamasi degildir)
rem  Konsol penceresi acmadan (pythonw ile) uygulamayi baslatir.
rem  Gerekli paketler eksikse requirements.txt'den otomatik kurar.
rem ===========================================================================

rem Bu .bat dosyasinin bulundugu klasore gec (kisayoldan/acilistan calissa bile)
cd /d "%~dp0"

rem --- Python'u bul -----------------------------------------------------------
set "PY="
set "PYW="
where python >nul 2>&1 && set "PY=python"
if not defined PY (
    where py >nul 2>&1 && set "PY=py -3"
)
if not defined PY (
    echo [HATA] Python bulunamadi. Lutfen Python 3 kurun: https://www.python.org/downloads/
    echo        Kurulumda "Add python.exe to PATH" secenegini isaretleyin.
    pause
    exit /b 1
)

where pythonw >nul 2>&1 && set "PYW=pythonw"
if not defined PYW (
    where pyw >nul 2>&1 && set "PYW=pyw -3"
)
rem pythonw yoksa normal python ile (konsol penceresiyle) calistir
if not defined PYW set "PYW=%PY%"

rem --- Gerekli paketleri kontrol et --------------------------------------------
%PY% -c "import PyQt5.QtWebEngineWidgets, requests" >nul 2>&1
if errorlevel 1 (
    echo Gerekli paketler kuruluyor, lutfen bekleyin...
    %PY% -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [HATA] Paketler kurulamadi. Yukaridaki hata mesajini kontrol edin.
        pause
        exit /b 1
    )
)

rem --- Uygulamayi baslat (bu pencere hemen kapanir) ----------------------------
start "" %PYW% "%~dp0main.py"
exit /b 0
