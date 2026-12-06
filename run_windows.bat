@echo off
cd /d "%~dp0"
python robrun_pro_standalone.py
if errorlevel 1 (
  echo.
  echo Could not start. Install Python 3.9+ with Tcl/Tk and try again.
  pause
)
