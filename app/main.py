from fastapi import FastAPI

from app.routers import debug
from app.routers.tasks import router

app = FastAPI(title="TaskBoard", version="0.1.0")
app.include_router(router)
app.include_router(debug.router)


@app.get("/health")
def health():
    return {"status": "ok"}
