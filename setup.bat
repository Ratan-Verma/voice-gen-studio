@echo off
REM One-time setup: creates a private Python environment and installs everything.
REM The environment lives OUTSIDE this folder so OneDrive/USB copies stay small.
setlocal
cd /d "%~dp0"
set "VENV=%USERPROFILE%\.venvs\voice-gen"

set "PY="
py -3.12 --version >nul 2>&1 && set "PY=py -3.12"
if not defined PY py -3.11 --version >nul 2>&1 && set "PY=py -3.11"
if not defined PY python --version >nul 2>&1 && set "PY=python"
if not defined PY (
  echo.
  echo  Python was not found. Install Python 3.12 from https://www.python.org/downloads/
  echo  and tick "Add python.exe to PATH" during install. Then run setup.bat again.
  pause
  exit /b 1
)

echo Using: %PY%
if not exist "%VENV%\Scripts\python.exe" (
  echo Creating environment in %VENV% ...
  %PY% -m venv "%VENV%" || (echo Failed to create environment & pause & exit /b 1)
)

"%VENV%\Scripts\python.exe" -m pip install --upgrade pip
"%VENV%\Scripts\python.exe" -m pip install -r requirements.txt || (echo Install failed & pause & exit /b 1)

if not exist ".env" copy ".env.example" ".env" >nul

echo.
echo Downloading the offline Kokoro voice model (~350 MB, one time only)...
"%VENV%\Scripts\python.exe" -c "import sys; sys.path.insert(0, '.'); from tts import kokoro; kokoro.download_model(print)" || echo  (Could not download now - it will download automatically the first time you use Kokoro.)

echo.
echo  Setup complete. Double-click run.bat to start Voice Gen.
pause
