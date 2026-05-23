import asyncio
from typing import Dict, Optional, List, Callable
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class ScheduledTask:
    def __init__(self, task_id: str, func: Callable, interval: float, 
                 args: tuple = (), kwargs: dict = None):
        self.task_id = task_id
        self.func = func
        self.interval = interval
        self.args = args
        self.kwargs = kwargs or {}
        self.last_run = None
        self.next_run = datetime.utcnow()
        self.running = False
        self._task: Optional[asyncio.Task] = None
    
    async def run(self):
        """Execute the scheduled task"""
        if self.running:
            return
        
        self.running = True
        try:
            await self.func(*self.args, **self.kwargs)
            self.last_run = datetime.utcnow()
        except Exception as e:
            logger.error(f"Task {self.task_id} error: {e}")
        finally:
            self.running = False
    
    def should_run(self) -> bool:
        """Check if task should run now"""
        return datetime.utcnow() >= self.next_run and not self.running
    
    def schedule_next(self):
        """Schedule next run"""
        self.next_run = datetime.utcnow() + timedelta(seconds=self.interval)


class SchedulerAgent:
    def __init__(self):
        self.tasks: Dict[str, ScheduledTask] = {}
        self._running = False
        self._scheduler_task: Optional[asyncio.Task] = None
    
    async def start(self):
        """Start the scheduler"""
        if self._running:
            return
        
        self._running = True
        self._scheduler_task = asyncio.create_task(self._scheduler_loop())
        logger.info("Scheduler started")
    
    async def stop(self):
        """Stop the scheduler"""
        self._running = False
        
        if self._scheduler_task:
            self._scheduler_task.cancel()
            try:
                await self._scheduler_task
            except asyncio.CancelledError:
                pass
        
        # Cancel all running tasks
        for task in self.tasks.values():
            if task._task:
                task._task.cancel()
        
        logger.info("Scheduler stopped")
    
    async def schedule_task(self, task_id: str, func: Callable, interval: float,
                           args: tuple = (), kwargs: dict = None) -> bool:
        """Schedule a recurring task"""
        if task_id in self.tasks:
            logger.warning(f"Task {task_id} already exists")
            return False
        
        task = ScheduledTask(task_id, func, interval, args, kwargs)
        self.tasks[task_id] = task
        logger.info(f"Scheduled task {task_id} with interval {interval}s")
        return True
    
    async def unschedule_task(self, task_id: str) -> bool:
        """Unschedule a task"""
        if task_id not in self.tasks:
            return False
        
        task = self.tasks[task_id]
        if task._task:
            task._task.cancel()
        
        del self.tasks[task_id]
        logger.info(f"Unscheduled task {task_id}")
        return True
    
    async def schedule_one_time(self, task_id: str, func: Callable, delay: float,
                               args: tuple = (), kwargs: dict = None):
        """Schedule a one-time task"""
        await asyncio.sleep(delay)
        try:
            await func(*args, **kwargs)
            logger.info(f"One-time task {task_id} completed")
        except Exception as e:
            logger.error(f"One-time task {task_id} error: {e}")
    
    async def get_task_status(self, task_id: str) -> Optional[Dict]:
        """Get status of a task"""
        task = self.tasks.get(task_id)
        if not task:
            return None
        
        return {
            "task_id": task.task_id,
            "interval": task.interval,
            "last_run": task.last_run.isoformat() if task.last_run else None,
            "next_run": task.next_run.isoformat() if task.next_run else None,
            "running": task.running
        }
    
    async def list_tasks(self) -> List[Dict]:
        """List all scheduled tasks"""
        return [
            await self.get_task_status(task_id)
            for task_id in self.tasks.keys()
        ]
    
    async def _scheduler_loop(self):
        """Main scheduler loop"""
        while self._running:
            for task_id, task in list(self.tasks.items()):
                if task.should_run():
                    task.schedule_next()
                    task._task = asyncio.create_task(task.run())
            
            await asyncio.sleep(1)  # Check every second


# Global scheduler agent instance
scheduler_agent = SchedulerAgent()
