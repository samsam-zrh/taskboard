from fastapi import FastAPI

from app.routers.tasks import router

app = FastAPI(title="TaskBoard", version="0.1.0")
app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok"}
