# app/routers/notes.py
from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy import select, desc, asc
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Note
from app.schemas import NoteIn, NoteOut, NotePatch

router = APIRouter(prefix="/notes", tags=["notes"])

# dependency: get a DB session per-request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def to_out(n: Note) -> NoteOut:
    return NoteOut(
        id=n.id,
        title=n.title,
        content=n.content,
        tags=n.tags,
        is_archived=n.is_archived,
        created_at=n.created_at,
        updated_at=n.updated_at,
    )

@router.post("", response_model=NoteOut, status_code=201)
def create_note(payload: NoteIn, db: Session = Depends(get_db)):
    note = Note(title=payload.title, content=payload.content)
    note.tags = payload.tags
    db.add(note)
    db.commit()
    db.refresh(note)
    return to_out(note)

@router.get("", response_model=list[NoteOut])
def list_notes(
    q: str | None = None,
    tag: str | None = None,
    archived: bool | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort: str = "-created_at",
    db: Session = Depends(get_db),
):
    # whitelist sort fields
    sortable = {"created_at": Note.created_at, "updated_at": Note.updated_at, "title": Note.title, "id": Note.id}
    sort_key = sort[1:] if sort.startswith("-") else sort
    order_col = sortable.get(sort_key, Note.created_at)
    order_by = desc(order_col) if sort.startswith("-") else asc(order_col)

    stmt = select(Note)

    if archived is not None:
        stmt = stmt.where(Note.is_archived == archived)

    if q:
        like = f"%{q}%"
        stmt = stmt.where((Note.title.like(like)) | (Note.content.like(like)))

    if tag:
        stmt = stmt.where(Note.tags_raw.like(f"%{tag}%"))

    rows = db.execute(stmt.order_by(order_by).offset(offset).limit(limit)).scalars().all()
    return [to_out(n) for n in rows]

@router.get("/{note_id}", response_model=NoteOut)
def get_note(note_id: int, db: Session = Depends(get_db)):
    n = db.get(Note, note_id)
    if not n:
        raise HTTPException(404, "note not found")
    return to_out(n)

@router.put("/{note_id}", response_model=NoteOut)
def replace_note(note_id: int, payload: NoteIn, db: Session = Depends(get_db)):
    n = db.get(Note, note_id)
    if not n:
        raise HTTPException(404, "note not found")
    n.title = payload.title
    n.content = payload.content
    n.tags = payload.tags
    db.add(n); db.commit(); db.refresh(n)
    return to_out(n)

@router.patch("/{note_id}", response_model=NoteOut)
def patch_note(note_id: int, payload: NotePatch, db: Session = Depends(get_db)):
    n = db.get(Note, note_id)
    if not n:
        raise HTTPException(404, "note not found")
    if payload.title is not None: n.title = payload.title
    if payload.content is not None: n.content = payload.content
    if payload.tags is not None: n.tags = payload.tags
    if payload.is_archived is not None: n.is_archived = payload.is_archived
    db.add(n); db.commit(); db.refresh(n)
    return to_out(n)

@router.delete("/{note_id}", status_code=204)
def delete_note(note_id: int, db: Session = Depends(get_db)):
    n = db.get(Note, note_id)
    if not n:
        raise HTTPException(404, "note not found")
    db.delete(n); db.commit()
