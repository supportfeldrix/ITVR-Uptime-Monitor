@echo off
chcp 65001 >nul
title Generate PRO Licence Key
cd /d "%~dp0"

REM Pick a Python that has the 'cryptography' library.
REM 1) Prefer the build venv if it exists.
set "PY="
if exist "build-venv\Scripts\python.exe" set "PY=build-venv\Scripts\python.exe"

REM 2) Otherwise, create a small dedicated key-tool venv (one-time).
if "%PY%"=="" (
  if not exist "keytool-venv\Scripts\python.exe" (
    echo Setting up the key tool for first use...
    python -m venv keytool-venv
    keytool-venv\Scripts\python.exe -m pip install --quiet --upgrade pip
    keytool-venv\Scripts\python.exe -m pip install --quiet cryptography
  )
  set "PY=keytool-venv\Scripts\python.exe"
)

echo.
"%PY%" licensing\generate_key.py

echo.
echo ------------------------------------------------------------
echo  Done. The key above was copied to your clipboard.
echo ------------------------------------------------------------
pause
