import time
from unittest.mock import patch, MagicMock

from backend.jobs import Job, JobManager, JobStatus

def test_job_creation():
    manager = JobManager()
    job = manager.create_job("127.0.0.1")
    assert job.job_id is not None
    assert job.target_ip == "127.0.0.1"
    assert job.status == JobStatus.RUNNING
    assert job.progress == 0.0
    assert job.eta_seconds == 0.0
    assert manager.get_job(job.job_id) == job

def test_job_progress_updates():
    manager = JobManager()
    job = manager.create_job("127.0.0.1")

    with patch('time.monotonic', return_value=job.start_time + 5):
        job.update_progress(time.monotonic())
        assert job.progress > 0.0
        assert job.eta_seconds > 0.0

    with patch('time.monotonic', return_value=job.start_time + 15):
        job.update_progress(time.monotonic())
        assert job.progress == 100.0 # Should clamp to 100%
        assert job.eta_seconds == 0.0

def test_job_status_completed():
    manager = JobManager()
    job = manager.create_job("127.0.0.1")
    manager.update_job_status(job.job_id, JobStatus.COMPLETED, result="mtr output")
    assert job.status == JobStatus.COMPLETED
    assert job.result == "mtr output"
    assert job.progress == 100.0
    assert job.eta_seconds == 0.0

def test_job_status_error():
    manager = JobManager()
    job = manager.create_job("127.0.0.1")
    manager.update_job_status(job.job_id, JobStatus.ERROR, error_message="mtr failed")
    assert job.status == JobStatus.ERROR
    assert job.error_message == "mtr failed"
    assert job.progress == 100.0
    assert job.eta_seconds == 0.0

def test_job_cancellation():
    manager = JobManager()
    job = manager.create_job("127.0.0.1")
    
    mock_process = MagicMock()
    mock_process.returncode = None # Simulate running process
    job.process = mock_process

    manager.cancel_job(job.job_id)
    assert job.status == JobStatus.CANCELLED
    assert job.error_message == "Job cancelled by user."
    assert job.progress == 100.0
    assert job.eta_seconds == 0.0
    mock_process.terminate.assert_called_once()

def test_job_cancellation_no_running_process():
    manager = JobManager()
    job = manager.create_job("127.0.0.1")
    
    # No process or process already finished
    job.process = None
    manager.cancel_job(job.job_id)
    assert job.status == JobStatus.RUNNING # Should not change status if no process to terminate

    job.process = MagicMock()
    job.process.returncode = 0 # Simulate finished process
    manager.cancel_job(job.job_id)
    assert job.status == JobStatus.RUNNING # Should not change status if no process to terminate
