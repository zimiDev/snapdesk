@echo off
setlocal
set "VENV=%LOCALAPPDATA%\snapdesk\venv"
powershell -NoProfile -NonInteractive -Command "$ErrorActionPreference = 'Stop'; Get-CimInstance Win32_Process -Filter 'Name=''pythonw.exe''' | Where-Object { $_.CommandLine -and $_.CommandLine.IndexOf($env:VENV + '\Scripts\pythonw.exe', [StringComparison]::OrdinalIgnoreCase) -ge 0 -and $_.CommandLine -like '*-m snapdesk listen*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -ErrorAction Stop }" >nul 2>&1
if errorlevel 1 goto failed
if exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\snapdesk.cmd" del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\snapdesk.cmd"
if exist "%VENV%" rmdir /s /q "%VENV%"
if exist "%VENV%" goto failed
if exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\snapdesk.cmd" goto failed
echo snapdesk is removed. Your snap samples stay in %APPDATA%\snapdesk
if not defined SNAPDESK_CI pause

exit /b 0

:failed
echo Removal did not finish. Close snapdesk and try again.
if not defined SNAPDESK_CI pause
exit /b 1
