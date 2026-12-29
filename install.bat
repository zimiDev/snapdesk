@echo off
setlocal
title snapdesk setup
cd /d "%~dp0"
set "VENV=%LOCALAPPDATA%\snapdesk\venv"

set "PY=py -3"
%PY% -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1 && goto found
set "PY=python"
%PY% -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1 && goto found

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
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" | Where-Object { $_.CommandLine -like '*snapdesk listen*' } | ForEach-Object { Stop-Process -Id $_.ProcessId }" >nul 2>&1
echo [1/3] Installing snapdesk, please wait...
%PY% -m venv "%VENV%"
if errorlevel 1 goto failed
"%VENV%\Scripts\python.exe" -m pip install --quiet --upgrade .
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
echo Done! snapdesk is listening. Snap your fingers.
goto end

:failed
echo.
echo Setup did not finish. Copy the messages above into a GitHub issue.
if defined SNAPDESK_CI exit /b 1

:end
pause
