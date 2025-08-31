import asyncio
import json
import logging
from typing import AsyncGenerator

from backend.jobs import JobManager, JobStatus
from backend.types import ProgressUpdate

logger = logging.getLogger(__name__)

async def event_generator(job_id: str, job_manager: JobManager) -> AsyncGenerator[str, None]:
    last_progress = -1.0
    last_eta = -1.0
    
    while True:
        job = job_manager.get_job(job_id)
        if not job:
            logger.warning(f"Job {job_id} not found for SSE.")
            break

        job.update_progress(asyncio.get_event_loop().time())

        if job.progress != last_progress or job.eta_seconds != last_eta:
            progress_update = ProgressUpdate(
                percent=round(job.progress, 2),
                eta_seconds=round(job.eta_seconds),
                status=job.status.value
            )
            yield f"data: {json.dumps(progress_update.model_dump())}\n\n"
            last_progress = job.progress
            last_eta = job.eta_seconds

        if job.status in [JobStatus.COMPLETED, JobStatus.CANCELLED, JobStatus.ERROR]:
            progress_update = ProgressUpdate(
                percent=round(job.progress, 2),
                eta_seconds=round(job.eta_seconds),
                status=job.status.value
            )
            yield f"event: end\ndata: {json.dumps(progress_update.model_dump())}\n\n"
            logger.info(f"SSE for job {job_id} finished with status {job.status.value}")
            break

        await asyncio.sleep(1)  # Update every second
