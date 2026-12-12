@echo off
REM Start Voice Gen for this PC only. Opens your browser automatically.
cd /d "%~dp0"
set "VENV=%USERPROFILE%\.venvs\voice-gen"
if not exist "%VENV%\Scripts\python.exe" (
  echo First time on this PC - running setup...
  call setup.bat
)
"%VENV%\Scripts\python.exe" app.py %*
pause
