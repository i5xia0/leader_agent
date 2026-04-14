from fastapi import FastAPI

from app.api.router import api_router
from app.db.session import init_db


app = FastAPI(title="Leader Agent Backend")
app.include_router(api_router, prefix="/api/v1")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
