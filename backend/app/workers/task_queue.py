import asyncio
import logging
from enum import Enum
from typing import Dict, Any, Callable, Optional, List
from dataclasses import dataclass
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import threading

logger = logging.getLogger(__name__)


class TaskStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(Enum):
    LOW = 1
    NORMAL = 2
    HIGH = 3


@dataclass
class Task:
    id: str
    type: str
    function: Callable
    args: tuple
    kwargs: dict
    priority: TaskPriority
    created_at: datetime
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    progress: float = 0.0


class TaskQueue:
    """Sistem antrian tugas untuk mengelola beban kerja aplikasi"""
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.tasks: Dict[str, Task] = {}
        self.queue: List[Task] = []
        self.lock = threading.Lock()
        self.running = True
        
    def add_task(self, task_id: str, task_type: str, function: Callable, 
                 args: tuple = (), kwargs: dict = {}, priority: TaskPriority = TaskPriority.NORMAL) -> Task:
        """Menambahkan tugas ke antrian"""
        with self.lock:
            task = Task(
                id=task_id,
                type=task_type,
                function=function,
                args=args,
                kwargs=kwargs,
                priority=priority,
                created_at=datetime.now(),
                status=TaskStatus.PENDING
            )
            
            self.tasks[task_id] = task
            self._insert_task_in_queue(task)
            
            logger.info(f"Tugas ditambahkan ke antrian: {task_id} ({task_type})")
            return task
    
    def _insert_task_in_queue(self, task: Task):
        """Menyisipkan tugas ke dalam antrian berdasarkan prioritas"""
        # Tambahkan tugas ke antrian dan urutkan berdasarkan prioritas
        self.queue.append(task)
        self.queue.sort(key=lambda x: x.priority.value, reverse=True)
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """Mendapatkan informasi tugas"""
        return self.tasks.get(task_id)
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Mendapatkan status tugas"""
        task = self.tasks.get(task_id)
        if not task:
            return None
        
        return {
            "id": task.id,
            "type": task.type,
            "status": task.status.value,
            "priority": task.priority.value,
            "created_at": task.created_at.isoformat(),
            "progress": task.progress,
            "result": task.result if task.status == TaskStatus.COMPLETED else None,
            "error": task.error if task.status == TaskStatus.FAILED else None
        }
    
    def cancel_task(self, task_id: str) -> bool:
        """Membatalkan tugas yang sedang menunggu"""
        with self.lock:
            task = self.tasks.get(task_id)
            if not task:
                return False
            
            if task.status in [TaskStatus.PENDING, TaskStatus.PROCESSING]:
                task.status = TaskStatus.CANCELLED
                if task in self.queue:
                    self.queue.remove(task)
                logger.info(f"Tugas dibatalkan: {task_id}")
                return True
            
            return False
    
    def process_next_task(self):
        """Memproses tugas berikutnya dalam antrian"""
        with self.lock:
            if not self.queue:
                return None
            
            # Ambil tugas dengan prioritas tertinggi
            task = self.queue.pop(0)
            task.status = TaskStatus.PROCESSING
        
        logger.info(f"Memproses tugas: {task.id}")
        
        try:
            # Eksekusi tugas
            result = task.function(*task.args, **task.kwargs)
            task.result = result
            task.status = TaskStatus.COMPLETED
            task.progress = 100.0
            
            logger.info(f"Tugas selesai: {task.id}")
        except Exception as e:
            task.error = str(e)
            task.status = TaskStatus.FAILED
            logger.error(f"Tugas gagal: {task.id}, error: {e}")
        
        return task
    
    def run_worker(self):
        """Worker thread untuk memproses tugas secara asynchronous"""
        while self.running:
            with self.lock:
                has_pending_tasks = len(self.queue) > 0
            
            if has_pending_tasks:
                self.process_next_task()
            else:
                # Tidak ada tugas, tunggu sebentar sebelum memeriksa lagi
                import time
                time.sleep(0.1)
    
    def start(self):
        """Memulai worker untuk memproses antrian"""
        worker_thread = threading.Thread(target=self.run_worker, daemon=True)
        worker_thread.start()
        logger.info("Task queue worker dimulai")
    
    def stop(self):
        """Menghentikan antrian tugas"""
        self.running = False
        self.executor.shutdown(wait=True)
        logger.info("Task queue dihentikan")


# Global task queue instance
task_queue: Optional[TaskQueue] = None


def get_task_queue() -> TaskQueue:
    global task_queue
    if task_queue is None:
        from ..core.config import settings
        task_queue = TaskQueue(max_workers=settings.MAX_PARALLEL_WORKERS)
        task_queue.start()
    return task_queue


def shutdown_task_queue():
    """Shutdown task queue saat aplikasi berhenti"""
    global task_queue
    if task_queue:
        task_queue.stop()
        task_queue = None