from pydantic import BaseModel

class ProgressUpdate(BaseModel):
    percent: float
    eta_seconds: float
    status: str
