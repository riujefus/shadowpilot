from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.worker_pool import worker_pool
from app.services.browser_manager import browser_manager
from app.services.activity_service import activity_service
from app.models.task import Task
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/bot", tags=["bot"])


class CreateWorkerRequest(BaseModel):
    worker_id: str
    name: str
    platform: str


class TaskRequest(BaseModel):
    worker_id: str
    task_type: str
    description: str

AUTO_START_URLS = {
    "facebook": "https://m.facebook.com",
    "instagram": "https://www.instagram.com",
    "tiktok": "https://www.tiktok.com",
    "generic": "https://example.com",
}


@router.post("/start")
async def start_bot(db: AsyncSession = Depends(get_db)):
    """Start the bot system"""
    try:
        await browser_manager.start()
        await worker_pool.start()
        workers = await worker_pool.list_workers()
        for worker in workers:
            target_url = AUTO_START_URLS.get(worker["platform"], AUTO_START_URLS["generic"])
            db.add(Task(
                worker_id=worker["worker_id"],
                task_type="navigate",
                description=target_url,
                status="pending"
            ))
            db.add(Task(
                worker_id=worker["worker_id"],
                task_type="screenshot",
                description="bootstrap screenshot on start",
                status="pending"
            ))
            await activity_service.log_activity(
                db,
                worker["worker_id"],
                worker["platform"],
                "bot_started",
                "success",
                details=f"Worker started; queued navigate={target_url} and screenshot bootstrap"
            )
        await db.commit()
        return {"status": "started"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stop")
async def stop_bot():
    """Stop the bot system"""
    try:
        await worker_pool.stop()
        await browser_manager.stop()
        return {"status": "stopped"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pause")
async def pause_bot():
    """Pause all workers"""
    for worker_id in worker_pool.workers:
        await worker_pool.pause_worker(worker_id)
    return {"status": "paused"}


@router.post("/resume")
async def resume_bot():
    """Resume all workers"""
    for worker_id in worker_pool.workers:
        await worker_pool.resume_worker(worker_id)
    return {"status": "resumed"}


@router.post("/workers")
async def create_worker(request: CreateWorkerRequest, db: AsyncSession = Depends(get_db)):
    """Create a new worker"""
    success = await worker_pool.create_worker(
        worker_id=request.worker_id,
        name=request.name,
        platform=request.platform,
        db=db
    )
    
    if success:
        await activity_service.log_activity(
            db, request.worker_id, request.platform, "worker_created", "success"
        )
        return {"status": "created", "worker_id": request.worker_id}
    
    raise HTTPException(status_code=400, detail="Failed to create worker")


@router.delete("/workers/{worker_id}")
async def delete_worker(worker_id: str, db: AsyncSession = Depends(get_db)):
    """Delete a worker"""
    success = await worker_pool.remove_worker(worker_id, db)
    
    if success:
        return {"status": "deleted", "worker_id": worker_id}
    
    raise HTTPException(status_code=404, detail="Worker not found")


@router.post("/workers/{worker_id}/pause")
async def pause_worker(worker_id: str):
    """Pause a specific worker"""
    success = await worker_pool.pause_worker(worker_id)
    
    if success:
        return {"status": "paused", "worker_id": worker_id}
    
    raise HTTPException(status_code=404, detail="Worker not found")


@router.post("/workers/{worker_id}/resume")
async def resume_worker(worker_id: str):
    """Resume a specific worker"""
    success = await worker_pool.resume_worker(worker_id)
    
    if success:
        return {"status": "resumed", "worker_id": worker_id}
    
    raise HTTPException(status_code=404, detail="Worker not found")


@router.post("/workers/{worker_id}/stop")
async def stop_worker(worker_id: str):
    """Stop a specific worker"""
    success = await worker_pool.stop_worker(worker_id)
    
    if success:
        return {"status": "stopped", "worker_id": worker_id}
    
    raise HTTPException(status_code=404, detail="Worker not found")
