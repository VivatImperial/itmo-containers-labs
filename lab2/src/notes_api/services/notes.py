from notes_api.db.repositories.notes import NotesRepository
from notes_api.schemas.note import NoteCreate, NoteOut


class NotesService:
    def __init__(self, repository: NotesRepository) -> None:
        self._repository = repository

    async def list_notes(self) -> list[NoteOut]:
        notes = await self._repository.list_all()
        return [NoteOut.model_validate(note) for note in notes]

    async def create_note(self, payload: NoteCreate) -> NoteOut:
        note = await self._repository.create(title=payload.title, body=payload.body)
        return NoteOut.model_validate(note)
