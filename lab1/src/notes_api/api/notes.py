from fastapi import APIRouter, Depends, status

from notes_api.core.config import settings
from notes_api.schemas.note import NoteCreate, NoteOut
from notes_api.services.notes import FileNotesService

router = APIRouter(prefix="/notes", tags=["notes"])


def get_notes_service() -> FileNotesService:
    return FileNotesService(settings.data_dir)


@router.get("", response_model=list[NoteOut])
async def list_notes(service: FileNotesService = Depends(get_notes_service)) -> list[NoteOut]:
    return service.list_notes()


@router.post("", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
async def create_note(
    payload: NoteCreate,
    service: FileNotesService = Depends(get_notes_service),
) -> NoteOut:
    return service.create_note(payload)
