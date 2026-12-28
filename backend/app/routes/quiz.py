import json
import uuid
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import Attempt
from app.schemas import QuizInput, Submit
from app.services.quiz_service import generate_quiz, evaluate

router = APIRouter()
# Generated answer keys stay on the backend until submission.
pending = {}

def prune():
    cutoff = datetime.now(timezone.utc) - timedelta(hours=2)
    for key in list(pending):
        if pending[key]["created"] < cutoff:
            del pending[key]

@router.post("/quiz/generate")
async def generate(data: QuizInput):
    questions = [q.model_dump() for q in await generate_quiz(data)]
    prune()
    key = str(uuid.uuid4())
    pending[key] = {"questions": questions, "topic": data.topic, "difficulty": data.difficulty, "created": datetime.now(timezone.utc)}
    return {"quiz_id": key, "questions": [{"question": q["question"], "options": q["options"]} for q in questions]}

def serialize(a):
    return {"id": a.attempt_id, "topic": a.topic, "difficulty": a.difficulty, "total_questions": a.total_questions, "correct_answers": a.correct_answers, "score": a.score, "attempted_at": a.attempted_at, "data": json.loads(a.questions_data)}

@router.post("/quiz/submit")
def submit(data: Submit, db: Session = Depends(get_db)):
    prune()
    quiz = pending.get(data.quiz_id)
    if not quiz:
        raise HTTPException(404, "Quiz expired or already submitted. Generate a new quiz.")
    correct, score = evaluate(quiz["questions"], data.answers)
    a = Attempt(user_id=1, topic=quiz["topic"], difficulty=quiz["difficulty"], total_questions=len(quiz["questions"]), correct_answers=correct, score=score, questions_data=json.dumps({"questions": quiz["questions"], "answers": data.answers}))
    db.add(a)
    db.commit()
    pending.pop(data.quiz_id, None)
    return serialize(a)

@router.get("/quiz/history")
def history(db: Session = Depends(get_db)):
    return [serialize(a) for a in db.scalars(select(Attempt).order_by(Attempt.attempted_at.desc()))]

@router.get("/quiz/history/{id}")
def detail(id: int, db: Session = Depends(get_db)):
    a = db.get(Attempt, id)
    if not a:
        raise HTTPException(404, "Quiz attempt not found.")
    return serialize(a)
