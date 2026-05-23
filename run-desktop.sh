#!/bin/bash
set -e

echo "Starting ShadowPilot Desktop..."

if ! command -v cargo >/dev/null 2>&1; then
  if [ -x "$HOME/.cargo/bin/cargo" ]; then
    export PATH="$HOME/.cargo/bin:$PATH"
  else
    echo ""
    echo "Rust/Cargo is required to run ShadowPilot as a Tauri desktop app."
    echo "Install Rust from https://rustup.rs, reopen this terminal, then run ./run-desktop.sh again."
    echo ""
    exit 1
  fi
fi

if command -v ollama >/dev/null 2>&1 && ! pgrep -x "ollama" >/dev/null 2>&1; then
  ollama serve &
  sleep 4
fi

echo "Starting FastAPI backend..."
BACKEND_PID=""
if command -v curl >/dev/null 2>&1 && curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1; then
  echo "Backend already running on port 8000."
else
  cd backend
  if [ ! -d "venv" ]; then
    python3 -m venv venv
  fi
  source venv/bin/activate
  pip install -r requirements.txt >/dev/null 2>&1
  playwright install chromium >/dev/null 2>&1
  python main.py &
  BACKEND_PID=$!
  cd ..
  sleep 4
fi

echo "Starting desktop frontend..."
cd frontend
if [ ! -d "node_modules" ]; then
  npm install
fi

cleanup() {
  if [ -n "$BACKEND_PID" ]; then
    kill "$BACKEND_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT

npm run tauri:dev
