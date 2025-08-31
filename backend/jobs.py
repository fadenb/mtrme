from dataclasses import dataclass, field
from enum import Enum
import time
from typing import Optional
import asyncio

class JobStatus(Enum):
    RUNNING = "running"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ERROR = "error"

@dataclass
class Job:
    job_id: str
    target_ip: str
    start_time: float = field(default_factory=time.monotonic)
    status: JobStatus = JobStatus.RUNNING
    progress: float = 0.0  # Percentage
    eta_seconds: float = 0.0
    result: Optional[str] = None
    error_message: Optional[str] = None
    process: Optional[asyncio.subprocess.Process] = None

    def update_progress(self, current_time: float, total_cycles: int = 10, cycle_interval: float = 1.0, overhead: float = 2.0) -> None:
        elapsed_time = current_time - self.start_time
        estimated_total_time = (total_cycles * cycle_interval) + overhead

        if self.status == JobStatus.COMPLETED:
            self.progress = 100.0
            self.eta_seconds = 0.0
        elif self.status == JobStatus.CANCELLED or self.status == JobStatus.ERROR:
            self.progress = 100.0
            self.eta_seconds = 0.0
        else:
            self.progress = min(100.0, (elapsed_time / estimated_total_time) * 100)
            self.eta_seconds = max(0.0, estimated_total_time - elapsed_time)


class JobManager:
    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}

    def create_job(self, target_ip: str) -> Job:
        job_id = str(time.time_ns())  # Simple unique ID
        job = Job(job_id=job_id, target_ip=target_ip)
        self._jobs[job_id] = job
        return job

    def get_job(self, job_id: str) -> Optional[Job]:
        return self._jobs.get(job_id)

    def update_job_status(self, job_id: str, status: JobStatus, result: Optional[str] = None, error_message: Optional[str] = None) -> None:
        job = self.get_job(job_id)
        if job:
            job.status = status
            if result:
                job.result = result
            if error_message:
                job.error_message = error_message
            job.update_progress(time.monotonic()) # Final update to clamp progress

    def cancel_job(self, job_id: str) -> None:
        job = self.get_job(job_id)
        if job and job.process and job.process.returncode is None:
            job.process.terminate()
            job.status = JobStatus.CANCELLED
            job.error_message = "Job cancelled by user."
            job.update_progress(time.monotonic())

job_manager: JobManager = JobManager()
