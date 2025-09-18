# app/schemas.py
from datetime import datetime
from pydantic import BaseModel, Field

class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str
    tags: list[str] = []

class NoteOut(NoteIn):
    id: int
    is_archived: bool
    created_at: datetime
    updated_at: datetime

class NotePatch(BaseModel):
    title: str | None = None
    content: str | None = None
    tags: list[str] | None = None
    is_archived: bool | None = None
