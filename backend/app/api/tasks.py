from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.task import Task
from app.services.worker_pool import worker_pool
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/tasks", tags=["tasks"])


class CreateTaskRequest(BaseModel):
    worker_id: str
    task_type: str
    description: str


@router.post("/")
async def create_task(request: CreateTaskRequest, db: AsyncSession = Depends(get_db)):
    """Create a new task"""
    if not await worker_pool.has_worker(request.worker_id):
        raise HTTPException(status_code=400, detail=f"Worker '{request.worker_id}' not found")

    task = Task(
        worker_id=request.worker_id,
        task_type=request.task_type,
        description=request.description,
        status="pending"
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    return {
        "id": task.id,
        "worker_id": task.worker_id,
        "task_type": task.task_type,
        "status": task.status,
        "created_at": task.created_at.isoformat() if task.created_at else None
    }


@router.get("/")
async def list_tasks(worker_id: Optional[str] = None, 
                   status: Optional[str] = None,
                   limit: int = 50,
                   db: AsyncSession = Depends(get_db)):
    """List tasks"""
    query = select(Task).order_by(desc(Task.created_at)).limit(limit)
    
    if worker_id:
        query = query.where(Task.worker_id == worker_id)
    
    if status:
        query = query.where(Task.status == status)
    
    result = await db.execute(query)
    tasks = result.scalars().all()
    
    return [
        {
            "id": t.id,
            "worker_id": t.worker_id,
            "task_type": t.task_type,
            "description": t.description,
            "status": t.status,
            "result": t.result,
            "error": t.error,
            "created_at": t.created_at.isoformat() if t.created_at else None,
            "completed_at": t.completed_at.isoformat() if t.completed_at else None
        }
        for t in tasks
    ]


@router.get("/{task_id}")
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    """Get task details"""
    result = await db.execute(
        select(Task).where(Task.id == task_id)
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return {
        "id": task.id,
        "worker_id": task.worker_id,
        "task_type": task.task_type,
        "description": task.description,
        "status": task.status,
        "result": task.result,
        "error": task.error,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "completed_at": task.completed_at.isoformat() if task.completed_at else None
    }
