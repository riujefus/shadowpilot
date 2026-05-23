from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os

from app.core.database import init_db
from app.api import status, bot, models, metrics, screenshots, activities, analytics, conversation, memory, tasks, browser
from app.websocket.activity_handler import activity_handler
from app.agents.scheduler_agent import scheduler_agent
from app.services.browser_manager import browser_manager
from app.services.ollama_service import ollama_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager"""
    # Startup
    os.makedirs("screenshots", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    os.makedirs("database", exist_ok=True)

    await init_db()
    await scheduler_agent.start()
    
    yield
    
    # Shutdown
    await scheduler_agent.stop()
    await browser_manager.stop()
    await ollama_service.close()


app = FastAPI(
    title="ShadowPilot AI Browser Workspace",
    description="Local-first AI Browser Workspace with embedded browser, AI vision, and automation",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(status.router)
app.include_router(bot.router)
app.include_router(models.router)
app.include_router(metrics.router)
app.include_router(screenshots.router)
app.include_router(activities.router)
app.include_router(analytics.router)
app.include_router(conversation.router)
app.include_router(memory.router)
app.include_router(tasks.router)
app.include_router(browser.router)

# WebSocket endpoint
@app.websocket("/ws/activity")
async def websocket_activity(websocket):
    """WebSocket endpoint for real-time activity updates"""
    await activity_handler.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except Exception:
        activity_handler.disconnect(websocket)


# Serve frontend
@app.get("/")
async def serve_frontend():
    """Serve the frontend application"""
    frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist", "index.html")
    if os.path.exists(frontend_path):
        return FileResponse(frontend_path)
    return {"message": "Frontend not built. Run 'npm run build' in frontend directory."}


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
