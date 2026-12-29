@echo off
setlocal
set "VENV=%LOCALAPPDATA%\snapdesk\venv"
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" | Where-Object { $_.CommandLine -like '*snapdesk listen*' } | ForEach-Object { Stop-Process -Id $_.ProcessId }" >nul 2>&1
if exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\snapdesk.cmd" del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\snapdesk.cmd"
if exist "%VENV%" rmdir /s /q "%VENV%"
echo snapdesk is removed. Your snap samples stay in %APPDATA%\snapdesk
if not defined SNAPDESK_CI pause
