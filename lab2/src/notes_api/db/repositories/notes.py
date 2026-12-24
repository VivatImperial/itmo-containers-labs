from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from notes_api.db.models.note import Note


class NotesRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_all(self) -> list[Note]:
        result = await self._session.execute(select(Note).order_by(Note.id))
        return list(result.scalars().all())

    async def create(self, title: str, body: str) -> Note:
        note = Note(title=title, body=body)
        self._session.add(note)
        await self._session.commit()
        await self._session.refresh(note)
        return note
