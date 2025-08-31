import asyncio
import json
import threading
import time
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.server import create_app
from backend.jobs import Job, JobManager, JobStatus


async def test_sse_events_stream():
    client = TestClient(create_app())
    job_manager = JobManager() # Create a new job manager for this test

    # Mock the job_manager in the server to use our test instance
    with patch('backend.server.job_manager', job_manager):
        job = job_manager.create_job("127.0.0.1")

        events = []
        
        def run_simulation():
            for i in range(1, 11):
                time.sleep(0.1) # Simulate 1 second passing in real time
                job.update_progress(job.start_time + i, total_cycles=10, cycle_interval=1.0, overhead=2.0)
            job_manager.update_job_status(job.job_id, JobStatus.COMPLETED, result="Test MTR Output")

        simulation_thread = threading.Thread(target=run_simulation)
        simulation_thread.start()

        with client.stream("GET", f"/events/{job.job_id}") as response:
            for chunk in response.iter_bytes():
                event_data = chunk.decode("utf-8").strip()
                for event_line in event_data.split("\n\n"):
                    event_line = event_line.strip()
                    if event_line.startswith("data:"):
                        events.append(json.loads(event_line[len("data:"):
].strip()))
                
                if job.status in [JobStatus.COMPLETED, JobStatus.CANCELLED, JobStatus.ERROR]:
                    break
        simulation_thread.join()

        assert len(events) > 0
        assert events[-1]["status"] == JobStatus.COMPLETED.value
        assert events[-1]["percent"] == 100.0
        assert events[-1]["eta_seconds"] == 0.0
