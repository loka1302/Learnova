import json
from fastapi import HTTPException
from pydantic import ValidationError
from app.schemas import QuizOutput
from app.services.ai_service import generate, prompt

def parse_quiz(raw: str, count: int):
    data = QuizOutput.model_validate_json(raw)
    if len(data.questions) != count or any(len(set(q.options)) != 4 or any(not s.strip() for s in q.options) for q in data.questions):
        raise ValueError("Invalid question count or options")
    return data.questions

async def generate_quiz(data):
    instruction = f"Subject: {data.subject}\nTopic: {data.topic}\nCount: {data.count}\nDifficulty: {data.difficulty}"
    for _ in range(2):
        raw = await generate(prompt("quiz", data.difficulty), [{"role": "user", "content": instruction}], structured=True)
        try:
            return parse_quiz(raw, data.count)
        except (ValueError, ValidationError):
            instruction += "\nReturn valid JSON matching the requested schema exactly."
    raise HTTPException(502, "The model returned an invalid quiz. Please generate it again.")

def evaluate(questions, answers):
    if len(answers) != len(questions) or any(a is not None and a not in range(4) for a in answers):
        raise HTTPException(422, "Provide one valid answer or blank for each question.")
    correct = sum(a == q["correct"] for a, q in zip(answers, questions))
    return correct, round(correct / len(questions) * 100, 2)
