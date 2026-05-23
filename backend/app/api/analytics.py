from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.agents.analytics_agent import analytics_agent
from typing import Optional

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/engagement/{worker_id}")
async def get_engagement_patterns(worker_id: str, 
                                 hours: int = 24,
                                 db: AsyncSession = Depends(get_db)):
    """Get engagement patterns for a worker"""
    patterns = await analytics_agent.analyze_engagement_patterns(db, worker_id, hours)
    return patterns


@router.get("/content/{worker_id}")
async def get_content_categories(worker_id: str, 
                                hours: int = 24,
                                db: AsyncSession = Depends(get_db)):
    """Get content categories for a worker"""
    categories = await analytics_agent.analyze_content_categories(db, worker_id, hours)
    return categories


@router.get("/mood/{worker_id}")
async def get_mood_patterns(worker_id: str, 
                           hours: int = 24,
                           db: AsyncSession = Depends(get_db)):
    """Get mood patterns for a worker"""
    moods = await analytics_agent.analyze_mood_patterns(db, worker_id, hours)
    return moods


@router.get("/timeline/{worker_id}")
async def get_interaction_timeline(worker_id: str, 
                                  hours: int = 24,
                                  db: AsyncSession = Depends(get_db)):
    """Get interaction timeline for a worker"""
    timeline = await analytics_agent.generate_interaction_timeline(db, worker_id, hours)
    return timeline


@router.get("/heatmap/{worker_id}")
async def get_relationship_heatmap(worker_id: str, 
                                  hours: int = 168,
                                  db: AsyncSession = Depends(get_db)):
    """Get relationship heatmap for a worker"""
    heatmap = await analytics_agent.calculate_relationship_heatmap(db, worker_id, hours)
    return heatmap


@router.get("/radar/{worker_id}")
async def get_interest_radar(worker_id: str, 
                           hours: int = 168,
                           db: AsyncSession = Depends(get_db)):
    """Get interest radar for a worker"""
    radar = await analytics_agent.generate_interest_radar(db, worker_id, hours)
    return radar


@router.get("/suggestions/{worker_id}")
async def get_analytics_suggestions(worker_id: str, db: AsyncSession = Depends(get_db)):
    """Get analytics-based suggestions"""
    suggestions = await analytics_agent.generate_suggestions(db, worker_id)
    return {"suggestions": suggestions}
