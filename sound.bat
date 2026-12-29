@echo off
rem Double-click to switch the snap sound on or off.
set "EXE=%LOCALAPPDATA%\snapdesk\venv\Scripts\python.exe"
if not exist "%EXE%" goto missing
"%EXE%" -m snapdesk sound toggle
goto end
:missing
echo Run install.bat first.
:end
if not defined SNAPDESK_CI pause
