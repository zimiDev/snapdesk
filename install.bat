@echo off
setlocal
title snapdesk setup
cd /d "%~dp0"
set "VENV=%LOCALAPPDATA%\snapdesk\venv"

set "PY=py -3"
%PY% -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1 && goto found
set "PY=python"
%PY% -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1 && goto found

if defined SNAPDESK_CI goto failed
echo Python is needed and was not found.
choice /m "Install it now"
if errorlevel 2 goto manual
winget install -e --id Python.Python.3.13
if errorlevel 1 goto manual
echo.
echo Python is installed. Close this window and double-click install.bat again.
goto end

:manual
echo Install Python from https://www.python.org/downloads/ and run install.bat again.
goto failed

:found
powershell -NoProfile -NonInteractive -Command "$ErrorActionPreference = 'Stop'; Get-CimInstance Win32_Process -Filter 'Name=''pythonw.exe''' | Where-Object { $_.CommandLine -and $_.CommandLine.IndexOf($env:VENV + '\Scripts\pythonw.exe', [StringComparison]::OrdinalIgnoreCase) -ge 0 -and $_.CommandLine -like '*-m snapdesk listen*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -ErrorAction Stop }" >nul 2>&1
if errorlevel 1 goto failed
echo [1/3] Installing snapdesk, please wait...
%PY% -m venv "%VENV%"
if errorlevel 1 goto failed
set "PACKAGE="
for %%W in ("%~dp0snapdesk-*.whl") do if exist "%%~fW" set "PACKAGE=%%~fW"
if not defined PACKAGE set "PACKAGE=."
"%VENV%\Scripts\python.exe" -m pip install --quiet --upgrade --force-reinstall "%PACKAGE%"
if errorlevel 1 goto failed
"%VENV%\Scripts\python.exe" -m pip check
if errorlevel 1 goto failed
if defined SNAPDESK_CI goto autostart

echo.
echo [2/3] Teaching it your snap (about 5 minutes).
choice /m "Do it now"
if errorlevel 2 goto autostart
set "LANGUAGE=en"
choice /c EU /m "Language: E = English, U = Uzbek"
if errorlevel 2 set "LANGUAGE=uz"
"%VENV%\Scripts\python.exe" -m snapdesk calibrate --lang %LANGUAGE%

:autostart
echo.
echo [3/3] Start with Windows.
set "MODE="
if defined SNAPDESK_CI goto register
choice /m "Require TWO quick snaps (fewer accidents)"
if not errorlevel 2 set "MODE=--double"

:register
"%VENV%\Scripts\python.exe" -m snapdesk install %MODE%
if errorlevel 1 goto failed
if defined SNAPDESK_CI exit /b 0
call "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\snapdesk.cmd"
echo.
if errorlevel 1 goto failed
echo Done! snapdesk is listening. Snap your fingers.
goto end

:failed
echo.
echo Setup did not finish. Copy the messages above into a GitHub issue.
if not defined SNAPDESK_CI pause
exit /b 1

:end
pause
exit /b 0
