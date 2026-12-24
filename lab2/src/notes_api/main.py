from fastapi import FastAPI
from sqlalchemy import text

from notes_api.api.notes import router as notes_router
from notes_api.core.config import settings
from notes_api.db.session import engine

app = FastAPI(title=settings.app_title)
app.include_router(notes_router)


@app.get("/health")
async def health() -> dict[str, str]:
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    return {"status": "ok"}
