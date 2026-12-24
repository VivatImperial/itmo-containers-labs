from fastapi import FastAPI

from notes_api.api.notes import router as notes_router
from notes_api.core.config import settings

app = FastAPI(title=settings.app_title)
app.include_router(notes_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
