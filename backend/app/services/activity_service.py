from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.activity import Activity
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class ActivityService:
    def __init__(self):
        pass
    
    async def log_activity(self, db: AsyncSession, worker_id: str, platform: str,
                          action: str, result: str, details: Optional[str] = None,
                          session_id: Optional[str] = None) -> Activity:
        """Log an activity"""
        activity = Activity(
            worker_id=worker_id,
            platform=platform,
            action=action,
            result=result,
            details=details,
            session_id=session_id
        )
        db.add(activity)
        await db.commit()
        await db.refresh(activity)
        return activity
    
    async def get_recent_activities(self, db: AsyncSession, limit: int = 100,
                                   worker_id: Optional[str] = None) -> List[Activity]:
        """Get recent activities"""
        query = select(Activity).order_by(desc(Activity.timestamp)).limit(limit)
        
        if worker_id:
            query = query.where(Activity.worker_id == worker_id)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_activities_by_session(self, db: AsyncSession, session_id: str,
                                       limit: int = 100) -> List[Activity]:
        """Get activities by session"""
        query = select(Activity).where(
            Activity.session_id == session_id
        ).order_by(desc(Activity.timestamp)).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_activity_stats(self, db: AsyncSession, hours: int = 24) -> dict:
        """Get activity statistics"""
        since = datetime.utcnow() - timedelta(hours=hours)
        
        result = await db.execute(
            select(Activity).where(Activity.timestamp >= since)
        )
        activities = result.scalars().all()
        
        stats = {
            "total": len(activities),
            "by_action": {},
            "by_result": {},
            "by_worker": {}
        }
        
        for activity in activities:
            # By action
            stats["by_action"][activity.action] = stats["by_action"].get(activity.action, 0) + 1
            
            # By result
            stats["by_result"][activity.result] = stats["by_result"].get(activity.result, 0) + 1
            
            # By worker
            stats["by_worker"][activity.worker_id] = stats["by_worker"].get(activity.worker_id, 0) + 1
        
        return stats


# Global activity service instance
activity_service = ActivityService()
