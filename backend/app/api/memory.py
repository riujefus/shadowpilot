from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.agents.memory_agent import memory_agent
from pydantic import BaseModel
from typing import Optional, List

router = APIRouter(prefix="/memory", tags=["memory"])


class NoteRequest(BaseModel):
    title: str
    content: str
    category: str = "general"


class SettingRequest(BaseModel):
    key: str
    value: str
    category: str = "general"


class SessionRequest(BaseModel):
    session_id: str
    worker_id: str
    platform: str
    metadata: Optional[dict] = None


@router.post("/sessions")
async def create_session(request: SessionRequest, db: AsyncSession = Depends(get_db)):
    """Create a new session"""
    session = await memory_agent.store_session(
        db,
        request.session_id,
        request.worker_id,
        request.platform,
        request.metadata
    )
    return {"session_id": session.session_id, "status": "created"}


@router.get("/sessions/{session_id}")
async def get_session(session_id: str, db: AsyncSession = Depends(get_db)):
    """Get session details"""
    session = await memory_agent.get_session(db, session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session.session_id,
        "worker_id": session.worker_id,
        "platform": session.platform,
        "status": session.status,
        "metadata": session.metadata_json
    }


@router.get("/sessions")
async def list_sessions(worker_id: Optional[str] = None, 
                       limit: int = 10,
                       db: AsyncSession = Depends(get_db)):
    """List sessions"""
    sessions = await memory_agent.get_recent_sessions(db, limit, worker_id)
    
    return [
        {
            "session_id": s.session_id,
            "worker_id": s.worker_id,
            "platform": s.platform,
            "status": s.status,
            "start_time": s.start_time.isoformat() if s.start_time else None
        }
        for s in sessions
    ]


@router.post("/notes")
async def create_note(request: NoteRequest, db: AsyncSession = Depends(get_db)):
    """Create a note"""
    note = await memory_agent.store_note(
        db,
        request.title,
        request.content,
        request.category
    )
    return {"id": note.id, "status": "created"}


@router.get("/notes")
async def list_notes(category: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    """List notes"""
    notes = await memory_agent.get_notes(db, category)
    
    return [
        {
            "id": n.id,
            "title": n.title,
            "content": n.content,
            "category": n.category,
            "updated_at": n.updated_at.isoformat() if n.updated_at else None
        }
        for n in notes
    ]


@router.get("/notes/search")
async def search_notes(query: str, db: AsyncSession = Depends(get_db)):
    """Search notes"""
    notes = await memory_agent.search_notes(db, query)
    
    return [
        {
            "id": n.id,
            "title": n.title,
            "content": n.content,
            "category": n.category
        }
        for n in notes
    ]


@router.post("/settings")
async def store_setting(request: SettingRequest, db: AsyncSession = Depends(get_db)):
    """Store a setting"""
    setting = await memory_agent.store_setting(
        db,
        request.key,
        request.value,
        request.category
    )
    return {"key": setting.key, "value": setting.value, "status": "saved"}


@router.get("/settings/{key}")
async def get_setting(key: str, db: AsyncSession = Depends(get_db)):
    """Get a setting"""
    value = await memory_agent.get_setting(db, key)
    
    if value is None:
        raise HTTPException(status_code=404, detail="Setting not found")
    
    return {"key": key, "value": value}


@router.get("/settings")
async def get_all_settings(category: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    """Get all settings"""
    settings = await memory_agent.get_all_settings(db, category)
    return settings


@router.get("/context/{worker_id}")
async def get_worker_context(worker_id: str, db: AsyncSession = Depends(get_db)):
    """Get full context for a worker"""
    context = await memory_agent.get_context_for_worker(db, worker_id)
    return context
