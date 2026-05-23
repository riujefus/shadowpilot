import asyncio
from typing import Dict, List, Optional
from app.models.worker import Worker
from app.models.task import Task
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from app.services.browser_manager import browser_manager
from app.services.activity_service import activity_service
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class WorkerPool:
    def __init__(self):
        self.workers: Dict[str, WorkerInstance] = {}
        self.max_workers = 5
        self._running = False
        self._loaded_from_db = False

    @property
    def is_running(self) -> bool:
        return self._running

    async def _ensure_workers_loaded(self):
        """Hydrate in-memory workers from DB once per process lifecycle."""
        if self._loaded_from_db:
            return

        async with AsyncSessionLocal() as db:
            result = await db.execute(select(Worker))
            db_workers = result.scalars().all()

        for item in db_workers:
            if item.worker_id in self.workers:
                continue
            instance = WorkerInstance(item.worker_id, item.name, item.platform)
            if item.status == "paused":
                instance.status = "paused"
                instance._paused = True
            elif item.status in {"running", "idle", "stopped"}:
                instance.status = item.status
            else:
                instance.status = "idle"
            self.workers[item.worker_id] = instance

        self._loaded_from_db = True

    async def _persist_worker_status(self, worker_id: str, status: str):
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(Worker).where(Worker.worker_id == worker_id)
            )
            worker = result.scalar_one_or_none()
            if worker:
                worker.status = status
                worker.last_activity = datetime.utcnow()
                await db.commit()
    
    async def start(self):
        """Start worker pool"""
        await self._ensure_workers_loaded()
        if self._running:
            return
        
        self._running = True
        for worker_id, worker in self.workers.items():
            if worker.status in {"idle", "stopped", "paused"}:
                was_paused = worker.status == "paused" or worker._paused
                await worker.start()
                if was_paused:
                    await worker.pause()
                await self._persist_worker_status(worker_id, worker.status)
        logger.info("Worker pool started")
    
    async def stop(self):
        """Stop all workers"""
        self._running = False
        
        for worker_id, worker in self.workers.items():
            await worker.stop()
            await self._persist_worker_status(worker_id, worker.status)
        logger.info("Worker pool stopped")
    
    async def create_worker(self, worker_id: str, name: str, platform: str, 
                           db: AsyncSession) -> bool:
        """Create a new worker"""
        await self._ensure_workers_loaded()
        if worker_id in self.workers:
            logger.warning(f"Worker {worker_id} already exists")
            return False
        
        if len(self.workers) >= self.max_workers:
            logger.warning(f"Max workers ({self.max_workers}) reached")
            return False

        existing = await db.execute(
            select(Worker).where(Worker.worker_id == worker_id)
        )
        if existing.scalar_one_or_none():
            logger.warning(f"Worker {worker_id} already exists in database")
            return False
        
        # Create worker in database
        initial_status = "running" if self._running else "idle"
        worker = Worker(
            worker_id=worker_id,
            name=name,
            platform=platform,
            status=initial_status
        )
        db.add(worker)
        await db.commit()
        
        # Create worker instance
        worker_instance = WorkerInstance(worker_id, name, platform)
        if self._running:
            await worker_instance.start()
        else:
            worker_instance.status = "idle"
        
        self.workers[worker_id] = worker_instance
        logger.info(f"Created worker {worker_id}")
        return True
    
    async def remove_worker(self, worker_id: str, db: AsyncSession) -> bool:
        """Remove a worker"""
        await self._ensure_workers_loaded()

        removed_from_memory = False
        if worker_id in self.workers:
            await self.workers[worker_id].stop()
            del self.workers[worker_id]
            removed_from_memory = True
        
        # Update database
        result = await db.execute(
            select(Worker).where(Worker.worker_id == worker_id)
        )
        worker = result.scalar_one_or_none()
        if worker:
            await db.delete(worker)
            await db.commit()
            logger.info(f"Removed worker {worker_id}")
            return True
        
        return removed_from_memory
    
    async def get_worker(self, worker_id: str) -> Optional['WorkerInstance']:
        """Get worker instance"""
        await self._ensure_workers_loaded()
        return self.workers.get(worker_id)
    
    async def list_workers(self) -> List[Dict]:
        """List all workers"""
        await self._ensure_workers_loaded()
        return [
            {
                "worker_id": w.worker_id,
                "name": w.name,
                "platform": w.platform,
                "status": w.status
            }
            for w in self.workers.values()
        ]

    async def has_worker(self, worker_id: str) -> bool:
        await self._ensure_workers_loaded()
        return worker_id in self.workers
    
    async def pause_worker(self, worker_id: str) -> bool:
        """Pause a worker"""
        await self._ensure_workers_loaded()
        worker = self.workers.get(worker_id)
        if worker:
            await worker.pause()
            await self._persist_worker_status(worker_id, worker.status)
            return True
        return False
    
    async def resume_worker(self, worker_id: str) -> bool:
        """Resume a worker"""
        await self._ensure_workers_loaded()
        worker = self.workers.get(worker_id)
        if worker:
            if worker.status == "stopped":
                await worker.start()
            await worker.resume()
            await self._persist_worker_status(worker_id, worker.status)
            return True
        return False
    
    async def stop_worker(self, worker_id: str) -> bool:
        """Stop a worker"""
        await self._ensure_workers_loaded()
        worker = self.workers.get(worker_id)
        if worker:
            await worker.stop()
            await self._persist_worker_status(worker_id, worker.status)
            return True
        return False


class WorkerInstance:
    def __init__(self, worker_id: str, name: str, platform: str):
        self.worker_id = worker_id
        self.name = name
        self.platform = platform
        self.status = "idle"
        self._task: Optional[asyncio.Task] = None
        self._paused = False
        self._stop_event = asyncio.Event()
    
    async def start(self):
        """Start worker"""
        if self._task and not self._task.done():
            self._paused = False
            self.status = "running"
            return
        self._paused = False
        self.status = "running"
        self._stop_event.clear()
        self._task = asyncio.create_task(self._run_loop())
        logger.info(f"Worker {self.worker_id} started")
    
    async def stop(self):
        """Stop worker"""
        self.status = "stopped"
        self._paused = False
        self._stop_event.set()
        
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None
        
        await browser_manager.close_context(self.worker_id)
        logger.info(f"Worker {self.worker_id} stopped")
    
    async def pause(self):
        """Pause worker"""
        self._paused = True
        self.status = "paused"
        logger.info(f"Worker {self.worker_id} paused")
    
    async def resume(self):
        """Resume worker"""
        self._paused = False
        self.status = "running"
        logger.info(f"Worker {self.worker_id} resumed")
    
    async def _run_loop(self):
        """Main worker loop"""
        while not self._stop_event.is_set():
            if self._paused:
                await asyncio.sleep(1)
                continue
            
            try:
                # Worker logic here
                await self._process_tasks()
                await asyncio.sleep(1)
            except Exception as e:
                logger.error(f"Worker {self.worker_id} error: {e}")
                await asyncio.sleep(5)
    
    async def _process_tasks(self):
        """Process pending tasks"""
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(Task).where(
                    Task.worker_id == self.worker_id,
                    Task.status == "pending"
                ).limit(1)
            )
            task = result.scalar_one_or_none()
            
            if task:
                await self._execute_task(db, task)
    
    async def _execute_task(self, db: AsyncSession, task: Task):
        """Execute a single task"""
        task.status = "in_progress"
        await db.commit()
        await activity_service.log_activity(
            db,
            self.worker_id,
            self.platform,
            f"task_started:{task.task_type}",
            "in_progress",
            details=task.description
        )
        
        try:
            # Task execution logic based on task_type
            if task.task_type == "navigate":
                # Parse URL from description
                url = task.description
                success = await browser_manager.navigate(self.worker_id, url)
                task.result = "success" if success else "failed"
            
            elif task.task_type == "screenshot":
                import os
                from app.core.config import settings
                filename = f"{self.worker_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                path = os.path.join(settings.SCREENSHOTS_DIR, filename)
                success = await browser_manager.screenshot(self.worker_id, path)
                task.result = path if success else "failed"
            
            else:
                task.result = f"ignored: unknown task_type '{task.task_type}'"
            
            task.status = "completed"
            task.completed_at = datetime.utcnow()
            await activity_service.log_activity(
                db,
                self.worker_id,
                self.platform,
                f"task_completed:{task.task_type}",
                "success",
                details=task.result
            )
            
        except Exception as e:
            task.status = "failed"
            task.error = str(e)
            logger.error(f"Task execution failed: {e}")
            await activity_service.log_activity(
                db,
                self.worker_id,
                self.platform,
                f"task_failed:{task.task_type}",
                "failed",
                details=str(e)
            )
        
        await db.commit()


# Global worker pool instance
worker_pool = WorkerPool()
