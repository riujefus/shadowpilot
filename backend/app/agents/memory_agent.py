from typing import Dict, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.session import Session
from app.models.activity import Activity
from app.models.screenshot import Screenshot
from app.models.note import Note
from app.models.setting import Setting
import json
import logging

logger = logging.getLogger(__name__)


class MemoryAgent:
    def __init__(self):
        pass
    
    async def store_session(self, db: AsyncSession, session_id: str, worker_id: str,
                          platform: str, metadata: Optional[Dict] = None) -> Session:
        """Store session information"""
        session = Session(
            session_id=session_id,
            worker_id=worker_id,
            platform=platform,
            metadata_json=json.dumps(metadata) if metadata else None
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)
        return session
    
    async def get_session(self, db: AsyncSession, session_id: str) -> Optional[Session]:
        """Retrieve session information"""
        result = await db.execute(
            select(Session).where(Session.session_id == session_id)
        )
        return result.scalar_one_or_none()
    
    async def get_recent_sessions(self, db: AsyncSession, limit: int = 10,
                                 worker_id: Optional[str] = None) -> List[Session]:
        """Get recent sessions"""
        query = select(Session).order_by(desc(Session.start_time)).limit(limit)
        
        if worker_id:
            query = query.where(Session.worker_id == worker_id)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def store_note(self, db: AsyncSession, title: str, content: str,
                       category: str = "general") -> Note:
        """Store a note"""
        note = Note(
            title=title,
            content=content,
            category=category
        )
        db.add(note)
        await db.commit()
        await db.refresh(note)
        return note
    
    async def get_notes(self, db: AsyncSession, category: Optional[str] = None) -> List[Note]:
        """Get notes"""
        query = select(Note).order_by(desc(Note.updated_at))
        
        if category:
            query = query.where(Note.category == category)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def search_notes(self, db: AsyncSession, query: str) -> List[Note]:
        """Search notes by content"""
        result = await db.execute(
            select(Note).where(
                Note.title.contains(query) | Note.content.contains(query)
            ).order_by(desc(Note.updated_at))
        )
        return result.scalars().all()
    
    async def store_setting(self, db: AsyncSession, key: str, value: str,
                           category: str = "general") -> Setting:
        """Store a setting"""
        # Check if setting exists
        result = await db.execute(
            select(Setting).where(Setting.key == key)
        )
        setting = result.scalar_one_or_none()
        
        if setting:
            setting.value = value
            setting.category = category
        else:
            setting = Setting(key=key, value=value, category=category)
            db.add(setting)
        
        await db.commit()
        await db.refresh(setting)
        return setting
    
    async def get_setting(self, db: AsyncSession, key: str) -> Optional[str]:
        """Get a setting value"""
        result = await db.execute(
            select(Setting).where(Setting.key == key)
        )
        setting = result.scalar_one_or_none()
        return setting.value if setting else None
    
    async def get_all_settings(self, db: AsyncSession, category: Optional[str] = None) -> Dict[str, str]:
        """Get all settings"""
        query = select(Setting)
        
        if category:
            query = query.where(Setting.category == category)
        
        result = await db.execute(query)
        settings = result.scalars().all()
        
        return {s.key: s.value for s in settings}
    
    async def get_context_for_worker(self, db: AsyncSession, worker_id: str) -> Dict:
        """Get full context for a worker"""
        # Get recent sessions
        sessions = await self.get_recent_sessions(db, limit=5, worker_id=worker_id)
        
        # Get recent activities
        result = await db.execute(
            select(Activity).where(Activity.worker_id == worker_id)
            .order_by(desc(Activity.timestamp)).limit(20)
        )
        activities = result.scalars().all()
        
        # Get recent screenshots
        result = await db.execute(
            select(Screenshot).where(Screenshot.worker_id == worker_id)
            .order_by(desc(Screenshot.timestamp)).limit(10)
        )
        screenshots = result.scalars().all()
        
        return {
            "worker_id": worker_id,
            "sessions": [
                {
                    "session_id": s.session_id,
                    "platform": s.platform,
                    "status": s.status,
                    "start_time": s.start_time.isoformat() if s.start_time else None
                }
                for s in sessions
            ],
            "activities": [
                {
                    "action": a.action,
                    "result": a.result,
                    "timestamp": a.timestamp.isoformat() if a.timestamp else None
                }
                for a in activities
            ],
            "screenshots": [
                {
                    "file_path": s.file_path,
                    "ai_summary": s.ai_summary,
                    "timestamp": s.timestamp.isoformat() if s.timestamp else None
                }
                for s in screenshots
            ]
        }
    
    async def summarize_session(self, db: AsyncSession, session_id: str) -> Dict:
        """Summarize a session"""
        session = await self.get_session(db, session_id)
        if not session:
            return {"error": "Session not found"}
        
        # Get activities for session
        result = await db.execute(
            select(Activity).where(Activity.session_id == session_id)
            .order_by(Activity.timestamp)
        )
        activities = result.scalars().all()
        
        # Get screenshots for session
        result = await db.execute(
            select(Screenshot).where(Screenshot.session_id == session_id)
            .order_by(Screenshot.timestamp)
        )
        screenshots = result.scalars().all()
        
        return {
            "session_id": session_id,
            "worker_id": session.worker_id,
            "platform": session.platform,
            "status": session.status,
            "start_time": session.start_time.isoformat() if session.start_time else None,
            "end_time": session.end_time.isoformat() if session.end_time else None,
            "activity_count": len(activities),
            "screenshot_count": len(screenshots),
            "activities": [
                {
                    "action": a.action,
                    "result": a.result,
                    "timestamp": a.timestamp.isoformat() if a.timestamp else None
                }
                for a in activities
            ]
        }


# Global memory agent instance
memory_agent = MemoryAgent()
