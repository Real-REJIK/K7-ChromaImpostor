@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || goto :failed
set "PYTHONHOME="
set "PYTHONPATH="
if not exist ".venv\Scripts\pythonw.exe" goto :setup
if not exist ".venv\Scripts\python.exe" goto :setup
if not exist "K7_ChromaImpostor_0.28.1_beta_NoAmbient.pyw" goto :failed
".venv\Scripts\python.exe" -c "import hid, tkinter" >nul 2>&1
if errorlevel 1 goto :setup
start "" "%CD%\.venv\Scripts\pythonw.exe" "%CD%\K7_ChromaImpostor_0.28.1_beta_NoAmbient.pyw"
if errorlevel 1 goto :failed
exit /b 0
:setup
echo Run install.bat first / Nejdrive spustte install.bat.
pause
exit /b 1
:failed
echo Cannot start. Extract all project files into one local folder.
echo Nelze spustit. Rozbalte vsechny soubory do jedne lokalni slozky.
pause
exit /b 1
