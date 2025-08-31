import asyncio
import logging
import os

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.responses import HTMLResponse, StreamingResponse, Response
from contextlib import asynccontextmanager
from typing import AsyncGenerator


# Configure logging
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(level=getattr(logging, log_level), format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

from backend.sse import event_generator
from backend.jobs import job_manager, JobStatus
from backend.ip_utils import get_client_ip

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Startup
    logger.info("Application startup.")
    yield
    # Shutdown
    logger.info("Application shutdown. Terminating any running mtr processes...")
    for job_id, job in job_manager._jobs.items():
        if job.process and job.process.returncode is None:
            logger.info(f"Terminating mtr process for job {job_id} (PID: {job.process.pid})...")
            job.process.terminate()
            try:
                await asyncio.wait_for(job.process.wait(), timeout=5)
                logger.info(f"MTR process for job {job_id} terminated.")
            except asyncio.TimeoutError:
                logger.warning(f"MTR process for job {job_id} did not terminate gracefully. Killing...")
                job.process.kill()
                await job.process.wait()
                logger.info(f"MTR process for job {job_id} killed.")
            job_manager.update_job_status(job_id, JobStatus.CANCELLED, error_message="Application shutting down.")

async def run_mtr(job_id: str, target_ip: str) -> None:
    job = job_manager.get_job(job_id)
    if not job:
        logger.error(f"Job {job_id} not found for mtr run.")
        return

    cmd = ["mtr", "-r", "-c", "10", "-z", "-b", "-w", target_ip]
    logger.info(f"Running mtr command: {' '.join(cmd)}")

    try:
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        job.process = process

        stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=120)
        
        if process.returncode == 0:
            job_manager.update_job_status(job_id, JobStatus.COMPLETED, result=stdout.decode('utf-8', errors='replace'))
            logger.info(f"MTR run for {target_ip} completed successfully.")
        else:
            error_message = stderr.decode('utf-8', errors='replace')
            job_manager.update_job_status(job_id, JobStatus.ERROR, error_message=f"MTR command failed: {error_message}")
            logger.error(f"MTR run for {target_ip} failed: {error_message}")

    except FileNotFoundError:
        job_manager.update_job_status(job_id, JobStatus.ERROR, error_message="mtr command not found. Please ensure mtr is installed and in your PATH.")
        logger.error("mtr command not found.")
    except asyncio.TimeoutError:
        if job.process:
            job.process.kill()
            await job.process.wait()
        job_manager.update_job_status(job_id, JobStatus.ERROR, error_message="MTR command timed out after 120 seconds.")
        logger.error(f"MTR run for {target_ip} timed out.")
    except Exception as e:
        job_manager.update_job_status(job_id, JobStatus.ERROR, error_message=f"An unexpected error occurred: {e}")
        logger.error(f"An unexpected error occurred during mtr run for {target_ip}: {e}")

def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan)

    app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
    current_dir = os.path.dirname(os.path.abspath(__file__))
    templates_dir = os.path.join(current_dir, "..", "frontend", "templates")
    templates = Jinja2Templates(directory=templates_dir)

    @app.get("/", response_class=HTMLResponse)
    async def read_root(request: Request) -> HTMLResponse:
        client_ip = get_client_ip(request)
        if not client_ip:
            # Handle case where IP cannot be determined
            return templates.TemplateResponse(request, "index.html", {"request": request, "error_message": "Could not determine client IP address."})

        job = job_manager.create_job(client_ip)
        asyncio.create_task(run_mtr(job.job_id, client_ip))

        logger.info(f"MTR run initiated for {client_ip} with job ID {job.job_id}")
        return templates.TemplateResponse(request, "index.html", {"request": request, "job_id": job.job_id, "target_ip": client_ip})

    @app.get("/events/{job_id}")
    async def sse_events(job_id: str) -> StreamingResponse:
        return StreamingResponse(event_generator(job_id, job_manager), media_type="text/event-stream")

    @app.get("/result/{job_id}")
    async def get_result(job_id: str) -> Response:
        job = job_manager.get_job(job_id)
        if job and job.result:
            return Response(content=job.result, media_type="text/plain")
        return Response(content="Job not found or result not available.", status_code=404, media_type="text/plain")

    @app.post("/cancel/{job_id}")
    async def cancel_job_endpoint(job_id: str) -> dict[str, str]:
        job = job_manager.get_job(job_id)
        if job:
            job_manager.cancel_job(job_id)
            return {"status": "success", "message": f"Job {job_id} cancelled."}
        return {"status": "error", "message": f"Job {job_id} not found."}

    return app
