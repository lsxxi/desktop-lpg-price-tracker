@echo off
setlocal EnableExtensions
chcp 65001 >nul
rem ===========================================================================
rem  Starts the app from the virtual environment (.venv) without a console.
rem  Runs setup.bat first if .venv does not exist yet.
rem  Uygulamayi sanal ortamdan (.venv) konsol penceresi acmadan baslatir.
rem  .venv yoksa once setup.bat calistirilir.
rem ===========================================================================
cd /d "%~dp0"

if not exist ".venv\Scripts\pythonw.exe" (
    echo First run: setting up / Ilk calistirma: kurulum yapiliyor...
    call "%~dp0setup.bat" /quiet
    if errorlevel 1 exit /b 1
)

start "" ".venv\Scripts\pythonw.exe" "%~dp0main.py"
exit /b 0
