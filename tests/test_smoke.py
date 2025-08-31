from fastapi.testclient import TestClient
from backend.server import create_app
from unittest.mock import patch
from backend.jobs import JobManager, Job, JobStatus

def test_read_root_success():
    client = TestClient(create_app())
    job_manager = JobManager()
    with patch('backend.server.job_manager', job_manager):
        with patch('backend.server.get_client_ip', return_value="127.0.0.1"):
            response = client.get("/")
        assert response.status_code == 200
        assert "MTRME" in response.text
        assert "Target IP: 127.0.0.1" in response.text
        assert "Job ID:" in response.text
        assert "Progress:" in response.text
        assert "Cancel</button>" in response.text

def test_read_root_no_ip():
    client = TestClient(create_app())
    job_manager = JobManager()
    with patch('backend.server.job_manager', job_manager):
        with patch('backend.ip_utils.get_client_ip', return_value=None):
            response = client.get("/")
            assert response.status_code == 200
            assert "Could not determine client IP address." in response.text

def test_get_result_success():
    client = TestClient(create_app())
    job_manager = JobManager()
    test_job_id = "test_job_123"
    test_result = "This is a test MTR result."
    job = Job(job_id=test_job_id, target_ip="127.0.0.1", status=JobStatus.COMPLETED, result=test_result)
    job_manager._jobs[test_job_id] = job

    with patch('backend.server.job_manager', job_manager):
        response = client.get(f"/result/{test_job_id}")
        assert response.status_code == 200
        assert response.json() == test_result

def test_get_result_job_not_found():
    client = TestClient(create_app())
    job_manager = JobManager()
    with patch('backend.server.job_manager', job_manager):
        response = client.get("/result/non_existent_job")
        assert response.status_code == 200
        assert response.json() == "Job not found or result not available."

def test_get_result_no_result_yet():
    client = TestClient(create_app())
    job_manager = JobManager()
    test_job_id = "test_job_456"
    job = Job(job_id=test_job_id, target_ip="127.0.0.1", status=JobStatus.RUNNING)
    job_manager._jobs[test_job_id] = job

    with patch('backend.server.job_manager', job_manager):
        response = client.get(f"/result/{test_job_id}")
        assert response.status_code == 200
        assert response.json() == "Job not found or result not available."
