from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import Conversation, Message, now
from app.schemas import ChatInput, ConversationInput, ConceptInput
from app.services.chat_service import chat_prompt, context_messages
from app.services.ai_service import generate
from app.services.notes_service import explain

router = APIRouter()

def find_conversation(db, id):
    item = db.get(Conversation, id)
    if not item:
        raise HTTPException(404, "Conversation not found.")
    return item

def serialize(c, full=False):
    data = {"id": c.conversation_id, "title": c.title, "updated_at": c.updated_at}
    if full:
        data["messages"] = [{"role": m.role, "content": m.content} for m in c.messages]
    return data

@router.post("/chat")
async def chat(data: ChatInput, db: Session = Depends(get_db)):
    c = find_conversation(db, data.conversation_id) if data.conversation_id else None
    messages = context_messages(c.messages if c else [], data.message)
    answer = await generate(chat_prompt(data.level), messages)
    if not c:
        c = Conversation(user_id=1, title=data.message[:100])
        db.add(c)
    c.messages.extend([Message(role="user", content=data.message), Message(role="assistant", content=answer)])
    c.updated_at = now()
    db.commit()
    return serialize(c, True)

@router.post("/conversations", status_code=201)
def create(data: ConversationInput, db: Session = Depends(get_db)):
    c = Conversation(user_id=1, title=data.title)
    db.add(c)
    db.commit()
    return serialize(c, True)

@router.get("/conversations")
def listing(db: Session = Depends(get_db)):
    return [serialize(c) for c in db.scalars(select(Conversation).order_by(Conversation.updated_at.desc()))]

@router.get("/conversations/{id}")
def detail(id: int, db: Session = Depends(get_db)):
    return serialize(find_conversation(db, id), True)

@router.delete("/conversations/{id}", status_code=204)
def delete(id: int, db: Session = Depends(get_db)):
    db.delete(find_conversation(db, id))
    db.commit()

@router.post("/concept/explain")
async def concept(data: ConceptInput):
    return {"content": await explain(data)}
