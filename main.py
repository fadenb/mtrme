import uvicorn
import os

from backend.server import create_app

if __name__ == "__main__":
    port = int(os.getenv("PORT", 9999))
    uvicorn.run(create_app(), host="0.0.0.0", port=port)
