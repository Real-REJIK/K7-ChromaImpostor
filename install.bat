@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || goto :badfolder
title K7+ ChromaImpostor - Setup / Instalace
echo.
echo K7+ ChromaImpostor 0.28.1 beta - Setup / Instalace
echo =================================================
echo Local Python environment / Lokalni prostredi Pythonu: .venv
echo No administrator rights needed / Bez prav spravce.
echo Internet is required for downloading dependencies.
echo Internet je nutny pro stazeni knihoven.
echo.
if not exist "requirements.txt" goto :missing
if not exist "K7_ChromaImpostor_0.28.1_beta.pyw" goto :missing
if not exist "K7_ChromaImpostor_0.28.1_beta_NoAmbient.pyw" goto :missing
set "PYTHONHOME="
set "PYTHONPATH="
set "CHECK=import sys,struct,tkinter,venv; assert struct.calcsize('P') == 8 and sys.version_info[:2] in ((3,11),(3,13),(3,14))"
if exist ".venv\Scripts\python.exe" goto :existing
if exist ".venv" goto :broken
rem First use a suitable Python already on PATH; otherwise try the launcher.
rem Avoid invoking the Microsoft Store alias on PATH if it is the only result.
set "PATHPY="
for /f "delims=" %%P in ('where python.exe 2^>nul') do if not defined PATHPY set "PATHPY=%%P"
if not defined PATHPY goto :launcher
if /i not "%PATHPY:WindowsApps\python.exe=%"=="%PATHPY%" goto :launcher
"%PATHPY%" -c "%CHECK%" >nul 2>&1
if not errorlevel 1 goto :create_path
:launcher
where py.exe >nul 2>&1
if errorlevel 1 goto :nopython
for %%V in (3.14 3.13 3.11) do (
    py -%%V -c "%CHECK%" >nul 2>&1
    if not errorlevel 1 (
        set "PYVER=%%V"
        goto :create_launcher
    )
)
goto :nopython
:create_path
"%PATHPY%" -m venv ".venv"
if errorlevel 1 goto :failed
goto :existing
:create_launcher
py -%PYVER% -m venv ".venv"
if errorlevel 1 goto :failed
:existing
".venv\Scripts\python.exe" -c "%CHECK%" >nul 2>&1
if errorlevel 1 goto :broken
if not exist ".venv\Scripts\pythonw.exe" goto :broken
".venv\Scripts\python.exe" -m pip --version >nul 2>&1
if errorlevel 1 goto :failed
".venv\Scripts\python.exe" --version
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --only-binary=:all: -r "requirements.txt"
if errorlevel 1 goto :failed
".venv\Scripts\python.exe" -c "import hid, tkinter; print('HIDAPI + Tkinter OK')"
if errorlevel 1 goto :failed
echo.
echo Setup complete / Instalace dokoncena.
echo Double-click Start_Ambient.bat or Start_NoAmbient.bat.
echo Spustte dvojklikem Start_Ambient.bat nebo Start_NoAmbient.bat.
if /i not "%~1"=="--no-pause" pause
exit /b 0
:nopython
echo Suitable 64-bit Python 3.11, 3.13 or 3.14 with Tkinter not found.
echo Vhodny 64bitovy Python 3.11, 3.13 nebo 3.14 s Tkinterem nenalezen.
echo Install Python from https://www.python.org/downloads/windows/
echo Then run install.bat again / Potom spustte install.bat znovu.
goto :error
:broken
echo Existing .venv is incomplete or incompatible.
echo Existujici .venv je neuplne nebo nekompatibilni.
echo Rename or remove ONLY .venv, then rerun install.bat.
echo Prejmenujte nebo odstrante POUZE .venv a spustte instalaci znovu.
goto :error
:missing
echo Project files missing. Extract the entire ZIP into one local folder.
echo Chybi soubory projektu. Rozbalte cely ZIP do jedne lokalni slozky.
goto :error
:badfolder
echo Cannot access project folder / Nelze otevrit slozku projektu.
goto :error
:failed
echo Setup failed. See the error above / Instalace selhala. Viz chyba vyse.
echo Check internet access and Python / Zkontrolujte internet a Python.
:error
if /i not "%~1"=="--no-pause" pause
exit /b 1
