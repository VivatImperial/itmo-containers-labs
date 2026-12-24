import json
from datetime import UTC, datetime
from pathlib import Path

from notes_api.schemas.note import NoteCreate, NoteOut


class FileNotesService:
    """Stores notes in a JSON file inside the mounted data directory."""

    def __init__(self, data_dir: Path) -> None:
        self._file = data_dir / "notes.json"
        data_dir.mkdir(parents=True, exist_ok=True)
        if not self._file.exists():
            self._file.write_text("[]", encoding="utf-8")

    def list_notes(self) -> list[NoteOut]:
        raw = json.loads(self._file.read_text(encoding="utf-8"))
        return [NoteOut.model_validate(item) for item in raw]

    def create_note(self, payload: NoteCreate) -> NoteOut:
        notes = self.list_notes()
        next_id = max((n.id for n in notes), default=0) + 1
        note = NoteOut(
            id=next_id,
            title=payload.title,
            body=payload.body,
            created_at=datetime.now(UTC),
        )
        notes.append(note)
        serialized = [n.model_dump(mode="json") for n in notes]
        self._file.write_text(json.dumps(serialized, ensure_ascii=False, indent=2), encoding="utf-8")
        return note
