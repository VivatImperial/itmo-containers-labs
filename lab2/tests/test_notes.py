import asyncio
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from notes_api.db.models.note import Base
from notes_api.db.session import get_session
from notes_api.main import app


def test_notes_crud(tmp_path: Path) -> None:
    db_url = f"sqlite+aiosqlite:///{tmp_path / 'test.db'}"
    test_engine = create_async_engine(db_url)
    test_session = async_sessionmaker(test_engine, expire_on_commit=False)

    async def init_models() -> None:
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    asyncio.run(init_models())

    async def override_session():
        async with test_session() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    try:
        client = TestClient(app)
        created = client.post("/notes", json={"title": "Lab 2", "body": "Compose"})
        assert created.status_code == 201
        assert created.json()["title"] == "Lab 2"

        listed = client.get("/notes")
        assert listed.status_code == 200
        assert len(listed.json()) == 1
    finally:
        app.dependency_overrides.clear()
        asyncio.run(test_engine.dispose())
