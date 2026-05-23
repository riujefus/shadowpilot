from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.worker_pool import worker_pool
from app.services.browser_manager import browser_manager
from app.services.ollama_service import ollama_service
from app.agents.vision_agent import vision_agent
from app.websocket.activity_handler import activity_handler

router = APIRouter(prefix="/status", tags=["status"])


@router.get("/")
async def get_status():
    """Get overall system status"""
    workers = await worker_pool.list_workers()
    bot_status = "running" if worker_pool.is_running else "stopped"
    return {
        "status": bot_status,
        "workers": len(workers),
        "websocket_connections": activity_handler.get_connection_count(),
        "browser_active": browser_manager.browser is not None
    }


@router.get("/workers")
async def get_workers_status():
    """Get all workers status"""
    return await worker_pool.list_workers()


@router.get("/models")
async def get_models_status():
    """Get available models"""
    models = await ollama_service.list_models()
    vision_ready = await vision_agent.is_vision_ready()
    return {
        "models": models,
        "ollama_online": await ollama_service.is_available(),
        "vision_enabled": vision_ready,
        "mode": "full" if vision_ready else "text-only",
        "active_vision_model": vision_agent.model,
    }
