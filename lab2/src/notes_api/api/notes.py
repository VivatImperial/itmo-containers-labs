from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from notes_api.db.repositories.notes import NotesRepository
from notes_api.db.session import get_session
from notes_api.schemas.note import NoteCreate, NoteOut
from notes_api.services.notes import NotesService

router = APIRouter(prefix="/notes", tags=["notes"])


def get_notes_service(session: AsyncSession = Depends(get_session)) -> NotesService:
    return NotesService(NotesRepository(session))


@router.get("", response_model=list[NoteOut])
async def list_notes(
    service: NotesService = Depends(get_notes_service),
) -> list[NoteOut]:
    return await service.list_notes()


@router.post("", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
async def create_note(
    payload: NoteCreate,
    service: NotesService = Depends(get_notes_service),
) -> NoteOut:
    return await service.create_note(payload)
