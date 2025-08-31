import logging
import os

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.responses import HTMLResponse, StreamingResponse


# Configure logging
log_level = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(level=getattr(logging, log_level), format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

from backend.sse import event_generator
from backend.jobs import job_manager

def create_app() -> FastAPI:
    app = FastAPI()

    app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
    templates = Jinja2Templates(directory="frontend/templates")

    @app.get("/", response_class=HTMLResponse)
    async def read_root(request: Request) -> HTMLResponse:
        logger.info("Root endpoint accessed.")
        return templates.TemplateResponse(request, "index.html", {"request": request})

    @app.get("/events/{job_id}")
    async def sse_events(job_id: str) -> StreamingResponse:
        return StreamingResponse(event_generator(job_id, job_manager), media_type="text/event-stream")

    return app
