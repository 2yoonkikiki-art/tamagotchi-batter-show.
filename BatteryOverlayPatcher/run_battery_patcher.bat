@echo off
cd /d "%~dp0"
py -3 -c "import tkinter; import keystone" >nul 2>nul
if errorlevel 1 (
  echo Python 3 with Tkinter and Keystone is required.
  echo Install Keystone with: py -3 -m pip install -r requirements.txt
  pause
  exit /b 1
)
py -3 battery_overlay_patcher.py
if errorlevel 1 pause
