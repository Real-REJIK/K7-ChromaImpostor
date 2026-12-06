@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
set "PYTHONHOME="
set "PYTHONPATH="
if not exist ".venv\Scripts\python.exe" (
  echo Run install.bat first / Nejdrive spustte install.bat.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -I "VirtualK7\manage_driver.py" uninstall
if errorlevel 1 pause
