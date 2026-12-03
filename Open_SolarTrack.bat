@echo off
setlocal
cd /d "%~dp0"
title SolarTrack Launcher

if not exist "app.py" (
  echo SolarTrack files are missing. Please extract the complete ZIP first.
  pause
  exit /b 1
)

where py >nul 2>nul
if not errorlevel 1 (
  set "PY=py -3"
) else (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python 3 is required. Install it once from https://www.python.org/downloads/
    echo During installation, select Add Python to PATH.
    pause
    exit /b 1
  )
  set "PY=python"
)

echo Preparing SolarTrack...
%PY% -c "import streamlit,pandas,matplotlib,numpy" >nul 2>nul
if errorlevel 1 (
  echo Installing required components for first use. Please wait...
  %PY% -m pip install -r requirements.txt
  if errorlevel 1 (
    echo Installation failed. Check your internet connection and try again.
    pause
    exit /b 1
  )
)

echo Opening SolarTrack in your browser...
%PY% launch_server.py
exit /b 0
