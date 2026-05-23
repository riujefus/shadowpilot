from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.activity_service import activity_service
from typing import Optional

router = APIRouter(prefix="/activities", tags=["activities"])


@router.get("/")
async def get_activities(worker_id: Optional[str] = None, 
                        limit: int = 100,
                        db: AsyncSession = Depends(get_db)):
    """Get recent activities"""
    activities = await activity_service.get_recent_activities(db, limit, worker_id)
    
    return [
        {
            "id": a.id,
            "worker_id": a.worker_id,
            "platform": a.platform,
            "action": a.action,
            "result": a.result,
            "details": a.details,
            "timestamp": a.timestamp.isoformat() if a.timestamp else None,
            "session_id": a.session_id
        }
        for a in activities
    ]


@router.get("/session/{session_id}")
async def get_session_activities(session_id: str, 
                                 limit: int = 100,
                                 db: AsyncSession = Depends(get_db)):
    """Get activities for a session"""
    activities = await activity_service.get_activities_by_session(db, session_id, limit)
    
    return [
        {
            "id": a.id,
            "worker_id": a.worker_id,
            "platform": a.platform,
            "action": a.action,
            "result": a.result,
            "details": a.details,
            "timestamp": a.timestamp.isoformat() if a.timestamp else None
        }
        for a in activities
    ]


@router.get("/stats/overview")
async def get_activity_stats(hours: int = 24, db: AsyncSession = Depends(get_db)):
    """Get activity statistics"""
    stats = await activity_service.get_activity_stats(db, hours)
    return stats
