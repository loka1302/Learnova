from sqlalchemy import select, func
from app.database.models import Conversation, Note, Attempt

def statistics(db):
    count = lambda model: db.scalar(select(func.count()).select_from(model)) or 0
    return {"chats": count(Conversation), "notes": count(Note), "quizzes": count(Attempt), "average": round(db.scalar(select(func.avg(Attempt.score))) or 0, 1)}

def activity(db):
    entries = []
    for c in db.scalars(select(Conversation).order_by(Conversation.updated_at.desc()).limit(10)):
        entries.append({"kind": "chat", "title": c.title, "date": c.updated_at, "id": c.conversation_id})
    for n in db.scalars(select(Note).order_by(Note.created_at.desc()).limit(10)):
        entries.append({"kind": "note", "title": n.topic, "date": n.created_at, "id": n.note_id})
    for a in db.scalars(select(Attempt).order_by(Attempt.attempted_at.desc()).limit(10)):
        entries.append({"kind": "quiz", "title": a.topic, "date": a.attempted_at, "id": a.attempt_id})
    return sorted(entries, key=lambda x: x["date"].isoformat(), reverse=True)[:10]
