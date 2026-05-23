@echo off
REM ShadowPilot Desktop Launcher for Windows
REM Starts local backend services, then opens the Tauri desktop shell when Rust/Cargo is available.

echo Starting ShadowPilot Desktop...

where cargo >nul 2>&1
if not "%ERRORLEVEL%"=="0" (
  if exist "%USERPROFILE%\.cargo\bin\cargo.exe" (
    set "PATH=%USERPROFILE%\.cargo\bin;%PATH%"
  ) else (
    echo.
    echo Rust/Cargo is required to run ShadowPilot as a Tauri desktop app.
    echo Install Rust from https://rustup.rs, reopen this terminal, then run run-desktop.bat again.
    echo.
    exit /b 1
  )
)

where ollama >nul 2>&1
if "%ERRORLEVEL%"=="0" (
  tasklist /FI "IMAGENAME eq ollama.exe" 2>NUL | find /I /N "ollama.exe">NUL
  if not "%ERRORLEVEL%"=="0" (
    start "Ollama" ollama serve
    timeout /t 4 /nobreak >nul
  )
) else (
  echo Ollama was not found in PATH. Backend will still start, but local AI calls may fail.
)

echo Starting FastAPI backend...
powershell -NoProfile -Command "try { Invoke-WebRequest -Uri http://127.0.0.1:8000/health -UseBasicParsing -TimeoutSec 2 | Out-Null; exit 0 } catch { exit 1 }" >nul 2>&1
if "%ERRORLEVEL%"=="0" (
  echo Backend already running on port 8000.
) else (
  cd backend
  if not exist "venv" (
    python -m venv venv
  )
  call venv\Scripts\activate.bat
  pip install -r requirements.txt >nul 2>&1
  playwright install chromium firefox >nul 2>&1
  start "ShadowPilot Backend" cmd /k "python main.py"
  cd ..
  timeout /t 4 /nobreak >nul
)

echo Starting desktop frontend...
cd frontend
if not exist "node_modules" (
  call npm install
)
call npm run tauri:dev
