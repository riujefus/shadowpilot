# ShadowPilot: Local-First AI Desktop Browser Workspace

## Overview

ShadowPilot is a production-grade, local-first AI Browser Workspace desktop application.
It combines a Tauri desktop shell, a React control surface, FastAPI backend services,
Playwright browser automation, Ollama local AI, analytics, memory, and workflow
management. All AI and browser automation run locally on the user's PC.

## Preview

### Frontend

![ShadowPilot Frontend](./fe.jpg)

### Backend

![ShadowPilot Backend](./be.jpg)

## Features

- Embedded Playwright browser (multi-tab, multi-session, multi-worker)
- Local AI vision and reasoning (Ollama, Qwen2.5-VL, Gemma Vision, Qwen3, Llama)
- Modular multi-agent system (Vision, Browser, Memory, Conversation, Analytics, Scheduler)
- 3-panel desktop layout: Sidebar | Browser Workspace | AI Panel
- Model Manager, Platform Manager, Activity Feed, Screenshot Center, Metrics, Memory Engine
- Social Intelligence analytics, Conversation Copilot, Workflow Builder
- Control Center, Settings, persistent SQLite memory
- Realtime WebSocket updates

## Tech Stack

**Desktop Frontend:** Tauri + React + Vite, TypeScript, TailwindCSS, shadcn/ui-style
components, Framer Motion, Recharts, Zustand, Axios, React Router, WebSocket, Lucide Icons

**Backend:** FastAPI, WebSocket, SQLAlchemy, SQLite, Asyncio, Playwright, Ollama API, Pillow,
OpenCV

## Project Structure

- `frontend/` - React app (UI, state, WebSocket client)
- `frontend/src-tauri/` - Tauri desktop shell, tray, native commands, desktop config
- `backend/` - FastAPI server (API, WebSocket, Playwright, AI agents)
- `database/` - SQLite DB, SQLAlchemy models
- `screenshots/` - Captured screenshots
- `logs/` - System logs

## Prerequisites

### Required

- Python 3.10+
- Node.js 18+
- Rust + Cargo for native Tauri desktop builds
- Ollama (for local AI)

### Install Ollama

```bash
# Linux/Mac
curl -fsSL https://ollama.com/install.sh | sh

# Windows
# Download from https://ollama.com/download
```

### Pull AI Models

```bash
# Vision model
ollama pull qwen2.5-vl

# Reasoning model
ollama pull qwen3
```

## Setup Instructions

### Backend Setup

1. Navigate to backend directory:

```bash
cd backend
```

1. Create virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

1. Install dependencies:

```bash
pip install -r requirements.txt
```

1. Install Playwright browsers:

```bash
playwright install chromium
```

1. Configure environment:

```bash
cp .env.example .env
# Edit .env with your settings
```

### Frontend Setup

1. Navigate to frontend directory:

```bash
cd frontend
```

1. Install dependencies:

```bash
npm install
```

## Run Instructions

### Start Desktop App

Windows:

```bat
run-desktop.bat
```

Linux:

```bash
chmod +x run-desktop.sh
./run-desktop.sh
```

The desktop launcher requires Rust/Cargo and opens the native Tauri desktop app.
It does not fall back to browser mode.

### Start Backend

```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py
```

Backend will run on <http://localhost:8000>.

### Start Frontend

```bash
cd frontend
npm run dev
```

Frontend will run on <http://localhost:3000>.

### Start Ollama (if not running)

```bash
ollama serve
```

## Usage

1. Open <http://localhost:3000> in your browser.
1. Navigate to Control Center to create workers.
1. Use Models page to manage AI models.
1. Navigate to different pages for various features:
   - Dashboard: Overview and stats
   - Control: Worker management and bot controls
   - Models: AI model management
   - Screenshots: Screenshot gallery and analysis
   - Activity: Real-time activity feed
   - Analytics: Engagement and social intelligence
   - Conversation: AI-powered conversation copilot
   - Social: Social intelligence analytics
   - Workflows: Visual workflow builder
   - Settings: Application configuration

## API Endpoints

### Status

- GET `/status/` - System status
- GET `/status/workers` - Workers status
- GET `/status/models` - Available models

### Bot Control

- POST `/bot/start` - Start bot system
- POST `/bot/stop` - Stop bot system
- POST `/bot/pause` - Pause all workers
- POST `/bot/resume` - Resume all workers
- POST `/bot/workers` - Create worker
- DELETE `/bot/workers/{worker_id}` - Delete worker
- POST `/bot/workers/{worker_id}/pause` - Pause worker
- POST `/bot/workers/{worker_id}/resume` - Resume worker
- POST `/bot/workers/{worker_id}/stop` - Stop worker

### Models

- GET `/models/` - List models
- POST `/models/pull` - Pull model
- DELETE `/models/{model_name}` - Delete model
- GET `/models/{model_name}` - Model info
- POST `/models/switch` - Switch active model
- GET `/models/active/current` - Get active models

### Screenshots

- POST `/screenshots/` - Take screenshot
- GET `/screenshots/` - List screenshots
- GET `/screenshots/{screenshot_id}` - Get screenshot details

### Activities

- GET `/activities/` - Get activities
- GET `/activities/session/{session_id}` - Get session activities
- GET `/activities/stats/overview` - Get activity stats

### Analytics

- GET `/analytics/engagement/{worker_id}` - Engagement patterns
- GET `/analytics/content/{worker_id}` - Content categories
- GET `/analytics/mood/{worker_id}` - Mood patterns
- GET `/analytics/timeline/{worker_id}` - Interaction timeline
- GET `/analytics/heatmap/{worker_id}` - Relationship heatmap
- GET `/analytics/radar/{worker_id}` - Interest radar
- GET `/analytics/suggestions/{worker_id}` - Analytics suggestions

### Conversation

- POST `/conversation/suggestions` - Generate reply suggestions
- POST `/conversation/tone-variants` - Generate tone variants
- POST `/conversation/summarize` - Summarize conversation
- POST `/conversation/sentiment` - Analyze sentiment
- POST `/conversation/intent` - Detect intent

### Memory

- POST `/memory/sessions` - Create session
- GET `/memory/sessions/{session_id}` - Get session
- GET `/memory/sessions` - List sessions
- POST `/memory/notes` - Create note
- GET `/memory/notes` - List notes
- GET `/memory/notes/search` - Search notes
- POST `/memory/settings` - Store setting
- GET `/memory/settings/{key}` - Get setting
- GET `/memory/settings` - Get all settings
- GET `/memory/context/{worker_id}` - Get worker context

### Tasks

- POST `/tasks/` - Create task
- GET `/tasks/` - List tasks
- GET `/tasks/{task_id}` - Get task

### Metrics

- GET `/metrics/` - Metrics overview
- GET `/metrics/{metric_name}` - Get specific metric
- GET `/metrics/activity/stats` - Activity metrics

### WebSocket

- WS `/ws/activity` - Real-time activity updates

## Development

### Backend Development

```bash
cd backend
source venv/bin/activate
# Install dev dependencies
pip install pytest pytest-asyncio
# Run tests
pytest
```

### Frontend Development

```bash
cd frontend
npm run dev  # Development server
npm run build  # Production build
npm run tauri:dev  # Native desktop development shell
npm run tauri:build  # Native desktop installer/bundle
npm run preview  # Preview production build
```

## Troubleshooting

### Ollama Connection Issues

- Ensure Ollama is running: `ollama serve`
- Check Ollama is accessible at <http://localhost:11434>
- Verify models are pulled: `ollama list`

### Browser Issues

- Ensure Playwright browsers are installed: `playwright install chromium`
- Check browser permissions if using headful mode

### Database Issues

- Delete `database/` directory to reset
- Ensure write permissions on `database/` directory

### Frontend Build Issues

- Delete `node_modules` and reinstall: `rm -rf node_modules && npm install`
- Clear Vite cache: `rm -rf .vite`

## License

MIT License

## Contributing

Contributions welcome! Please read the contributing guidelines before submitting PRs.

---
