from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from app.models.metric import Metric
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class MetricService:
    def __init__(self):
        pass
    
    async def record_metric(self, db: AsyncSession, metric_name: str, metric_value: float,
                          worker_id: Optional[str] = None) -> Metric:
        """Record a metric"""
        metric = Metric(
            metric_name=metric_name,
            metric_value=metric_value,
            worker_id=worker_id
        )
        db.add(metric)
        await db.commit()
        await db.refresh(metric)
        return metric
    
    async def get_metrics(self, db: AsyncSession, metric_name: str,
                         hours: int = 24, worker_id: Optional[str] = None) -> List[Metric]:
        """Get metrics by name"""
        since = datetime.utcnow() - timedelta(hours=hours)
        
        query = select(Metric).where(
            Metric.metric_name == metric_name,
            Metric.timestamp >= since
        ).order_by(desc(Metric.timestamp))
        
        if worker_id:
            query = query.where(Metric.worker_id == worker_id)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def get_metric_summary(self, db: AsyncSession, metric_name: str,
                                hours: int = 24) -> dict:
        """Get metric summary statistics"""
        since = datetime.utcnow() - timedelta(hours=hours)
        
        result = await db.execute(
            select(
                func.avg(Metric.metric_value).label('avg'),
                func.min(Metric.metric_value).label('min'),
                func.max(Metric.metric_value).label('max'),
                func.count(Metric.metric_value).label('count')
            ).where(
                Metric.metric_name == metric_name,
                Metric.timestamp >= since
            )
        )
        
        row = result.one()
        return {
            "avg": float(row.avg) if row.avg else 0,
            "min": float(row.min) if row.min else 0,
            "max": float(row.max) if row.max else 0,
            "count": row.count
        }
    
    async def get_all_metric_names(self, db: AsyncSession) -> List[str]:
        """Get all unique metric names"""
        result = await db.execute(
            select(Metric.metric_name).distinct()
        )
        return [row[0] for row in result.all()]


# Global metric service instance
metric_service = MetricService()
