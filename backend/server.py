from fastapi import FastAPI

def create_app() -> FastAPI:
    app = FastAPI()

    @app.get("/")
    async def read_root() -> str:
        return "OK: scaffold ready"

    return app
