from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.screenshot import Screenshot
from app.services.browser_manager import browser_manager
from app.agents.vision_agent import vision_agent
from app.websocket.activity_handler import activity_handler
from pydantic import BaseModel
from typing import Optional
import os
from datetime import datetime
from app.core.config import settings

router = APIRouter(prefix="/screenshots", tags=["screenshots"])


class ScreenshotRequest(BaseModel):
    worker_id: str
    platform: str
    session_id: Optional[str] = None


@router.post("/")
async def take_screenshot(request: ScreenshotRequest, db: AsyncSession = Depends(get_db)):
    """Take a screenshot for a worker"""
    try:
        # Generate filename
        filename = f"{request.worker_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        file_path = os.path.join(settings.SCREENSHOTS_DIR, filename)
        
        # Take screenshot
        success = await browser_manager.screenshot(request.worker_id, file_path)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to take screenshot")
        
        # Analyze with vision agent
        analysis = await vision_agent.analyze_screenshot(file_path)
        ocr_text = await vision_agent.extract_text(file_path)
        summary = await vision_agent.summarize_visual(file_path)
        vision_enabled = await vision_agent.is_vision_ready()
        
        # Save to database
        screenshot = Screenshot(
            worker_id=request.worker_id,
            platform=request.platform,
            file_path=file_path,
            ocr_text=ocr_text.get("text") if ocr_text else None,
            ai_summary=summary,
            analysis_data=str(analysis) if analysis else None,
            session_id=request.session_id
        )
        db.add(screenshot)
        await db.commit()
        await db.refresh(screenshot)
        
        # Broadcast via WebSocket
        await activity_handler.broadcast({
            "type": "screenshot",
            "worker_id": request.worker_id,
            "platform": request.platform,
            "file_path": file_path,
            "analysis": analysis
        })
        
        return {
            "id": screenshot.id,
            "file_path": file_path,
            "analysis": analysis,
            "ocr_text": ocr_text.get("text") if ocr_text else None,
            "summary": summary,
            "mode": "full" if vision_enabled else "text-only",
            "vision_enabled": vision_enabled,
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def list_screenshots(worker_id: Optional[str] = None, 
                          limit: int = 50,
                          db: AsyncSession = Depends(get_db)):
    """List screenshots"""
    query = select(Screenshot).order_by(desc(Screenshot.timestamp)).limit(limit)
    
    if worker_id:
        query = query.where(Screenshot.worker_id == worker_id)
    
    result = await db.execute(query)
    screenshots = result.scalars().all()
    
    return [
        {
            "id": s.id,
            "worker_id": s.worker_id,
            "platform": s.platform,
            "file_path": s.file_path,
            "ai_summary": s.ai_summary,
            "timestamp": s.timestamp.isoformat() if s.timestamp else None
        }
        for s in screenshots
    ]


@router.get("/{screenshot_id}")
async def get_screenshot(screenshot_id: int, db: AsyncSession = Depends(get_db)):
    """Get screenshot details"""
    result = await db.execute(
        select(Screenshot).where(Screenshot.id == screenshot_id)
    )
    screenshot = result.scalar_one_or_none()
    
    if not screenshot:
        raise HTTPException(status_code=404, detail="Screenshot not found")
    
    return {
        "id": screenshot.id,
        "worker_id": screenshot.worker_id,
        "platform": screenshot.platform,
        "file_path": screenshot.file_path,
        "ocr_text": screenshot.ocr_text,
        "ai_summary": screenshot.ai_summary,
        "analysis_data": screenshot.analysis_data,
        "timestamp": screenshot.timestamp.isoformat() if screenshot.timestamp else None,
        "session_id": screenshot.session_id
    }
