from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import Note
from app.schemas import NoteInput, SaveNote
from app.services.notes_service import generate_notes

router = APIRouter()

def serialize(n):
    return {"id": n.note_id, "subject": n.subject, "topic": n.topic, "format": n.format, "content": n.content, "created_at": n.created_at}

def find(db, id):
    n = db.get(Note, id)
    if not n:
        raise HTTPException(404, "Note not found.")
    return n

@router.post("/notes/generate")
async def generate(data: NoteInput):
    return {"content": await generate_notes(data)}

@router.post("/notes", status_code=201)
def save(data: SaveNote, db: Session = Depends(get_db)):
    n = Note(user_id=1, **data.model_dump())
    db.add(n)
    db.commit()
    return serialize(n)

@router.get("/notes")
def listing(db: Session = Depends(get_db)):
    return [serialize(n) for n in db.scalars(select(Note).order_by(Note.created_at.desc()))]

@router.get("/notes/{id}")
def detail(id: int, db: Session = Depends(get_db)):
    return serialize(find(db, id))

@router.delete("/notes/{id}", status_code=204)
def delete(id: int, db: Session = Depends(get_db)):
    db.delete(find(db, id))
    db.commit()
