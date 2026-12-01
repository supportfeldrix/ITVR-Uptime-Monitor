@echo off
chcp 65001 >nul
title Build Uptime Monitoring EXE
echo.
echo ============================================================
echo   Building Uptime Monitoring (Windows .exe)
echo ============================================================
echo.

cd /d "%~dp0"

REM 1. Create/activate a build virtual environment
IF NOT EXIST "build-venv\Scripts\activate.bat" (
  echo [1/4] Creating build virtual environment...
  python -m venv build-venv
)
call build-venv\Scripts\activate.bat

echo [2/4] Installing app dependencies + PyInstaller...
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt
python -m pip install --quiet pyinstaller

echo [3/4] Running PyInstaller...
pyinstaller UptimeMonitor.spec --noconfirm

echo [4/4] Done.
echo.
echo   The executable is at:  dist\UptimeMonitor.exe
echo.
echo   To ship it: copy dist\UptimeMonitor.exe together with LICENSE.txt
echo   (the exe creates its database and keys next to itself on first run).
echo.
pause
