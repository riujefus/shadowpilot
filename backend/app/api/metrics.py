from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.metric_service import metric_service
from app.services.activity_service import activity_service
from typing import Optional

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/")
async def get_metrics_overview(db: AsyncSession = Depends(get_db)):
    """Get metrics overview"""
    metric_names = await metric_service.get_all_metric_names(db)
    
    overview = {}
    for name in metric_names:
        summary = await metric_service.get_metric_summary(db, name)
        overview[name] = summary
    
    return overview


@router.get("/{metric_name}")
async def get_metric(metric_name: str, hours: int = 24, 
                     worker_id: Optional[str] = None, 
                     db: AsyncSession = Depends(get_db)):
    """Get specific metric data"""
    metrics = await metric_service.get_metrics(db, metric_name, hours, worker_id)
    
    return {
        "metric_name": metric_name,
        "hours": hours,
        "worker_id": worker_id,
        "data": [
            {
                "value": m.metric_value,
                "timestamp": m.timestamp.isoformat() if m.timestamp else None
            }
            for m in metrics
        ]
    }


@router.get("/activity/stats")
async def get_activity_stats(hours: int = 24, db: AsyncSession = Depends(get_db)):
    """Get activity statistics"""
    stats = await activity_service.get_activity_stats(db, hours)
    return stats
