@echo off
REM Start Voice Gen so OTHER PCs on the same Wi-Fi/network can use it in their browser.
REM Windows may ask to allow Python through the firewall - choose "Private networks".
REM Tip: set APP_PASSWORD in .env to require a login.
cd /d "%~dp0"
set "VENV=%USERPROFILE%\.venvs\voice-gen"
if not exist "%VENV%\Scripts\python.exe" (
  echo First time on this PC - running setup...
  call setup.bat
)
"%VENV%\Scripts\python.exe" app.py --lan
pause
