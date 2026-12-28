import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from app.schemas import ChatInput
from app.services.chat_service import chat_prompt, context_messages
from app.services.quiz_service import evaluate, parse_quiz
import json
from types import SimpleNamespace

def test_chat_context_and_level():
    previous = [SimpleNamespace(role="user", content="What is a process?")]
    assert context_messages(previous, "Example?") == [{"role":"user","content":"What is a process?"},{"role":"user","content":"Example?"}]
    assert "Advanced" in chat_prompt("Advanced")

def test_empty_input():
    with pytest.raises(ValidationError):
        ChatInput(message="   ")

def test_scoring():
    assert evaluate([{"correct":0},{"correct":2},{"correct":1},{"correct":3},{"correct":0}], [0,1,None,3,0]) == (3,60)
    with pytest.raises(HTTPException):
        evaluate([{"correct":0}], [7])

def test_quiz_validation():
    q = {"question":"Which?", "options":["a","b","c","d"], "correct":0, "explanation":"A is correct."}
    assert len(parse_quiz(json.dumps({"questions":[q]*5}), 5)) == 5
    with pytest.raises(ValueError):
        parse_quiz(json.dumps({"questions":[q]*4}), 5)
    with pytest.raises(ValueError):
        parse_quiz(json.dumps({"questions":[{**q,"options":["a","a","c","d"]}]*5}), 5)
